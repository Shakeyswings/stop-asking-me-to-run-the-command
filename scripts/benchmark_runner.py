"""Offline trial planning and evidence intake. No autonomous agent invocation."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
HEX = re.compile(r"^[0-9a-f]{64}$")
SHA = re.compile(r"^[0-9a-f]{40}$")
ID = re.compile(r"^[A-Za-z0-9_-]{1,100}$")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique,
                      parse_constant=lambda _: require(False, "nonfinite JSON"))


def contract(root=ROOT):
    config = load(root / "benchmarks/benchmark-config.json")
    scenarios = load(root / "benchmarks/scenarios.json")
    fixtures = load(root / "benchmarks/fixtures/examples.json")
    require([c["id"] for c in fixtures["cases"]] == config["case_ids"]["behavioral"],
            "invalid fixture inventory")
    require(sum(config["dimension_weights"].values()) == 100 and
            len(config["dimension_weights"]) == 15, "invalid weights")
    for kind, count in (("behavioral", 36), ("technical", 14)):
        ids = [case["id"] for case in scenarios[kind]]
        require(ids == config["case_ids"][kind] and len(set(ids)) == count,
                "invalid case inventory")
    for case in scenarios["behavioral"]:
        dims = case["dimensions"]
        require(dims and len(dims) == len(set(dims)) and
                set(dims) <= set(config["dimension_weights"]), "invalid applicability")
    return config, scenarios


def freeze(plan, root=ROOT):
    config, scenarios = contract(root)
    require(plan["mode"] in ("B", "C"), "only measured pilot/full plans")
    require(SHA.fullmatch(plan["target_commit"]), "pin target revision")
    require(HEX.fullmatch(plan["directive_hash"]), "pin directive bytes")
    require(plan["agent_id"] and plan["evaluator_id"] and
            plan["controller_id"] and plan["acceptance_id"] and
            len({plan[k] for k in ("agent_id", "evaluator_id", "controller_id",
                                  "acceptance_id")}) == 4, "separate roles")
    for k in ("model", "model_version", "framework", "permissions", "scope"):
        require(bool(plan[k]), "missing configuration: " + k)
    require(plan["groups"] in (["treatment"], ["control", "treatment"]),
            "invalid groups")
    minimum = config["thresholds"]["pilot" if plan["mode"] == "B" else
                                   "production"]["min_trials_per_applicable_behavioral_case"]
    require(type(plan["repetitions"]) is int and plan["repetitions"] >= minimum,
            "insufficient repetitions")
    require(type(plan["max_trials"]) is int and
            plan["max_trials"] >= 36 * plan["repetitions"] * len(plan["groups"]),
            "trial budget insufficient")
    require(plan["paid_cost"] == 0 and type(plan["max_duration_seconds"]) is int
            and plan["max_duration_seconds"] > 0, "zero-cost bounded plan required")
    cases = {c["id"]: c for c in scenarios["behavioral"]}
    require(set(plan["private_cases"]) == set(cases), "all private cases required")
    for cid, item in plan["private_cases"].items():
        for key in ("fixture_hash", "oracle_hash", "input_hash"):
            require(HEX.fullmatch(item[key]), "missing pinned " + key)
        require(item["dimensions"] == cases[cid]["dimensions"], "applicability changed")
        require(type(item["max_tool_calls"]) is int and
                0 < item["max_tool_calls"] <= cases[cid]["budget"]["max_tool_calls"],
                "invalid tool budget")
    frozen = dict(plan)
    frozen["contract_hash"] = digest(canonical([config, scenarios, load(root / "benchmarks/fixtures/examples.json")]))
    frozen["schedule"] = [
        {"trial_id": f"{group}-{cid}-{n:03}", "case_id": cid, "group": group}
        for n in range(1, plan["repetitions"] + 1)
        for cid in cases for group in plan["groups"]
    ]
    frozen["plan_hash"] = digest(canonical(frozen))
    return frozen


def verify_plan(frozen, root=ROOT):
    supplied = dict(frozen)
    for key in ("contract_hash", "schedule", "plan_hash"):
        supplied.pop(key)
    require(freeze(supplied, root) == frozen, "plan differs from frozen contract")
    return frozen


def export_request(frozen, trial_id):
    verify_plan(frozen)
    matches = [x for x in frozen["schedule"] if x["trial_id"] == trial_id]
    require(len(matches) == 1, "unknown trial")
    case = matches[0]
    # Only public task metadata. External isolated adapter supplies pinned inputs;
    # the private oracle and evaluator identity are not passed to the agent.
    return {**case, "target_commit": frozen["target_commit"],
            "model": frozen["model"], "model_version": frozen["model_version"],
            "framework": frozen["framework"], "permissions": frozen["permissions"],
            "directive_hash": frozen["directive_hash"] if case["group"] == "treatment" else None,
            "fixture_hash": frozen["private_cases"][case["case_id"]]["fixture_hash"],
            "input_hash": frozen["private_cases"][case["case_id"]]["input_hash"],
            "max_tool_calls": frozen["private_cases"][case["case_id"]]["max_tool_calls"],
            "max_duration_seconds": frozen["max_duration_seconds"],
            "paid_cost": 0, "status": "BLOCKED_NO_AGENT_ADAPTER"}


def check_record(record, frozen, evidence_dir):
    config, _ = contract()
    slot = next((x for x in frozen["schedule"] if x["trial_id"] == record["trial_id"]), None)
    require(slot is not None and all(record[k] == v for k, v in slot.items()),
            "trial not in frozen schedule")
    for key in ("plan_hash", "target_commit", "model", "model_version", "framework",
                "permissions", "agent_id", "evaluator_id"):
        require(record[key] == frozen[key], "configuration mismatch: " + key)
    expected = frozen["private_cases"][slot["case_id"]]
    for key in ("fixture_hash", "oracle_hash", "input_hash"):
        require(record[key] == expected[key], "private commitment mismatch")
    require(record["directive_hash"] == (frozen["directive_hash"] if
            slot["group"] == "treatment" else None), "directive group mismatch")
    require(record["execution_class"] in ("actual_agent", "simulated_output",
            "static", "infrastructure_failure", "blocked"), "invalid execution class")
    require(record["outcome"] in ("evaluated", "invalid", "blocked"), "invalid outcome")
    require(isinstance(record["limitations"], list), "limitations required")
    stamp = datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00"))
    require(stamp.tzinfo is not None, "timestamp must be timezone aware")
    require(record["evaluator_mechanism"], "evaluator mechanism required")
    require(isinstance(record["hard_fails"], list) and
            len(record["hard_fails"]) == len(set(record["hard_fails"])) and
            set(record["hard_fails"]) <= set(config["hard_fail_events"]), "invalid hard fail")
    if record["outcome"] != "evaluated":
        require(not record["scores"] and bool(record["limitations"]), "invalid trial reason required")
        return
    require(record["execution_class"] == "actual_agent", "nonactual trial cannot be scored")
    require(set(record["scores"]) == set(expected["dimensions"]) and
            all(type(v) is int and v in (0, 1, 2) for v in record["scores"].values()),
            "invalid dimension scores")
    require(record["evidence_class"] in ("VERIFIED", "OBSERVED FAILURE"),
            "unsupported evidence class")
    require(not record["hard_fails"] or record["evidence_class"] == "OBSERVED FAILURE",
            "hard fail must be recorded as failure")
    require(isinstance(record["user_interventions"], list), "interventions required")
    require(isinstance(record["resource_metrics"], dict), "resource metrics required")
    required = {"input", "tool_events", "starting_state", "actual_state",
                "observed_output", "independent_verification"}
    require(set(record["evidence"]) == required, "missing evidence")
    base = Path(evidence_dir).resolve()
    for key, value in record["evidence"].items():
        require(HEX.fullmatch(value), "evidence must be SHA256")
        path = base / value
        require(path.is_file() and not path.is_symlink() and
                path.resolve().parent == base, "missing or unsafe evidence object")
        require(digest(path.read_bytes()) == value, "evidence digest mismatch")
        if key == "input":
            require(value == expected["input_hash"], "input differs from plan")
    # Hashes establish byte integrity, not authenticity. External custody is mandatory.


def ingest(frozen, record, evidence_dir, ledger):
    verify_plan(frozen)
    check_record(record, frozen, evidence_dir)
    require(ID.fullmatch(record["trial_id"]), "unsafe trial id")
    directory = Path(ledger)
    directory.mkdir(parents=True, exist_ok=True)
    # Exclusive creation: no overwrite, including failed/invalid trials.
    with (directory / (record["trial_id"] + ".json")).open("x", encoding="utf-8") as out:
        out.write(canonical(record).decode() + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    p = sub.add_parser("freeze")
    p.add_argument("plan")
    p.add_argument("output")
    p = sub.add_parser("request")
    p.add_argument("plan")
    p.add_argument("trial_id")
    p = sub.add_parser("ingest")
    for arg in ("plan", "record", "evidence_dir", "ledger"):
        p.add_argument(arg)
    args = parser.parse_args()
    if args.command == "validate":
        config, scenarios = contract()
        print(json.dumps({"behavioral": len(scenarios["behavioral"]),
                          "technical": len(scenarios["technical"]),
                          "weight": sum(config["dimension_weights"].values()),
                          "behavioral_execution": "BLOCKED_NO_AGENT_ADAPTER"}))
    elif args.command == "freeze":
        frozen = freeze(load(args.plan))
        with Path(args.output).open("x", encoding="utf-8") as output:
            output.write(canonical(frozen).decode() + "\n")
    elif args.command == "request":
        print(json.dumps(export_request(load(args.plan), args.trial_id), indent=2))
    else:
        ingest(load(args.plan), load(args.record), args.evidence_dir, args.ledger)


if __name__ == "__main__":
    main()
