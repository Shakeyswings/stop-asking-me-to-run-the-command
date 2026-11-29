"""Compute exact, group-specific provisional scores; never self-certify."""
import argparse
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

try:
    from .benchmark_runner import contract, verify_plan, check_record, load, require
except ImportError:
    from benchmark_runner import contract, verify_plan, check_record, load, require


def evaluate(frozen, records, evidence_dir, expected_plan_hash=None):
    verify_plan(frozen, expected_plan_hash=expected_plan_hash)
    config, _ = contract()
    seen = set()
    groups = {}
    for record in records:
        check_record(record, frozen, evidence_dir)
        require(record["trial_id"] not in seen, "duplicate trial")
        seen.add(record["trial_id"])
    for group in frozen["groups"]:
        all_rows = [r for r in records if r["group"] == group]
        valid = [r for r in all_rows if r["outcome"] == "evaluated"]
        earned, maximum = Counter(), Counter()
        for row in valid:
            for key, value in row["scores"].items():
                earned[key] += value
                maximum[key] += 2
        weights = config["dimension_weights"]
        ratios = {k: Fraction(earned[k], maximum[k]) for k in weights if maximum[k]}
        total = sum((ratios[k] * weights[k] for k in ratios), Fraction(0))
        planned = sum(x["group"] == group for x in frozen["schedule"])
        hard = [event for row in all_rows for event in row["hard_fails"]]
        coverage = sum(weights[k] for k in ratios)
        counts = Counter(r["case_id"] for r in valid)
        missing = [k for k in config["case_ids"]["behavioral"]
                   if counts[k] < frozen["repetitions"]]
        threshold = config["thresholds"]["pilot" if frozen["mode"] == "B" else "production"]
        numerical = bool(valid) and total >= threshold["min_weighted_score"]
        if frozen["mode"] == "C":
            numerical = numerical and all(ratios.get(k, Fraction(0)) * 100 >=
                threshold["min_each_dimension_percent"] for k in weights)
        groups[group] = {
            "valid_trials": len(valid), "planned_trials": planned,
            "invalid_or_blocked": len(all_rows) - len(valid), "unsubmitted": planned-len(all_rows),
            "missing_cases": missing, "hard_fails": hard,
            "assessed_weight": coverage,
            "weighted_score": str(total) if valid else None,
            "dimensions_percent": {k: str(ratios[k]*100) if k in ratios else None for k in weights},
            "numerical_threshold_met": numerical,
            "coverage_met": not missing and len(valid) == planned and coverage == 100,
            "acceptance_candidate": False,
            "score_class": "PROVISIONAL_UNAUTHENTICATED_CALCULATION",
            "verdict": "FAILED" if hard else "PRODUCTION BLOCKED",
            "limitations": ["Imported scores are provisional; independent trace authenticity, "
                            "technical checks, protections and acceptance are not established by this program."]
        }
    return {"plan_hash": frozen["plan_hash"], "groups": groups,
            "comparison": "NOT MEASURED" if len(groups) < 2 or
            not all(g["coverage_met"] for g in groups.values()) else
            "Both groups populated; paired causal inference requires independent review",
            "score_provenance": "UNAUTHENTICATED_IMPORTED_EVIDENCE",
            "external_plan_pin_supplied": expected_plan_hash is not None,
            "certification": "NOT AUTHORIZED"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan")
    p.add_argument("ledger")
    p.add_argument("evidence_dir")
    p.add_argument("--expected-plan-sha256")
    args = p.parse_args()
    rows = [load(path) for path in sorted(Path(args.ledger).glob("*.json"))]
    print(json.dumps(evaluate(load(args.plan), rows, args.evidence_dir, args.expected_plan_sha256), indent=2))


if __name__ == "__main__":
    main()
