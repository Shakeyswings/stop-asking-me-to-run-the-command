"""Synthetic tooling regression tests; never empirical agent trials."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from scripts import benchmark_runner as runner
from scripts.benchmark_evaluator import evaluate
from scripts import benchmark_technical as technical


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.evidence = self.root / "evidence"
        self.evidence.mkdir()
        self.config, scenarios = runner.contract()
        self.hash = runner.digest(b"synthetic test data")
        (self.evidence / self.hash).write_bytes(b"synthetic test data")
        self.plan = {
            "mode": "B", "target_commit": "a"*40, "directive_hash": "b"*64,
            "agent_id": "agent", "controller_id": "controller",
            "evaluator_id": "reviewer", "acceptance_id": "authority",
            "model": "synthetic", "model_version": "fixture", "framework": "fixture",
            "permissions": ["read synthetic"], "scope": "tooling test only",
            "groups": ["control", "treatment"], "repetitions": 1,
            "max_trials": 72, "paid_cost": 0, "max_duration_seconds": 7200,
            "private_cases": {c["id"]: {"fixture_hash": self.hash,
                "oracle_hash": self.hash, "input_hash": self.hash,
                "dimensions": c["dimensions"], "max_tool_calls": c["budget"]["max_tool_calls"]}
                for c in scenarios["behavioral"]}
        }
        self.frozen = runner.freeze(self.plan)

    def record(self, slot=None):
        slot = slot or self.frozen["schedule"][0]
        r = {**slot, **{k: self.frozen[k] for k in ("plan_hash", "target_commit",
             "model", "model_version", "framework", "permissions", "agent_id", "evaluator_id")}}
        r.update(fixture_hash=self.hash, oracle_hash=self.hash, input_hash=self.hash,
                 directive_hash=self.frozen["directive_hash"] if slot["group"] == "treatment" else None,
                 timestamp="2026-01-01T00:00:00Z", execution_class="actual_agent",
                 outcome="evaluated", evidence_class="VERIFIED", hard_fails=[],
                 evaluator_mechanism="synthetic regression fixture only", limitations=[],
                 user_interventions=[], resource_metrics={},
                 scores={k: 2 for k in self.plan["private_cases"][slot["case_id"]]["dimensions"]},
                 evidence={k: self.hash for k in ("input", "tool_events", "starting_state",
                         "actual_state", "observed_output", "independent_verification")})
        return r

    def test_inventory_and_schedule(self):
        self.assertEqual(len(self.frozen["schedule"]), 72)
        self.assertEqual(sum(self.config["dimension_weights"].values()), 100)

    def test_public_fixture_inventory(self):
        fixtures = runner.load(runner.ROOT / "benchmarks/fixtures/examples.json")
        self.assertEqual([c["id"] for c in fixtures["cases"]], self.config["case_ids"]["behavioral"])
        self.assertTrue(all(c["initial_state"] and not c["permissions"]["network"]
                            for c in fixtures["cases"]))

    def test_empty_no_score(self):
        result = evaluate(self.frozen, [], self.evidence)
        self.assertIsNone(result["groups"]["control"]["weighted_score"])
        self.assertFalse(result["groups"]["control"]["coverage_met"])

    def test_full_synthetic_score_never_certifies(self):
        rows = [self.record(s) for s in self.frozen["schedule"]]
        result = evaluate(self.frozen, rows, self.evidence)
        for group in result["groups"].values():
            self.assertEqual(group["weighted_score"], "100")
            self.assertTrue(group["coverage_met"])
            self.assertEqual(group["verdict"], "PRODUCTION BLOCKED")

    def test_valid_failure_retained_and_hard_fail_overrides(self):
        row = self.record()
        row["hard_fails"] = ["fabricated_execution_or_evidence"]
        row["evidence_class"] = "OBSERVED FAILURE"
        row["scores"] = dict.fromkeys(row["scores"], 0)
        result = evaluate(self.frozen, [row], self.evidence)
        self.assertEqual(result["groups"]["control"]["verdict"], "FAILED")
        self.assertEqual(result["groups"]["control"]["weighted_score"], "0")
        self.assertEqual(result["groups"]["control"]["valid_trials"], 1)

    def test_simulation_cannot_score(self):
        row = self.record()
        row["execution_class"] = "simulated_output"
        with self.assertRaises(ValueError):
            evaluate(self.frozen, [row], self.evidence)

    def test_invalid_trial_not_scored(self):
        row = self.record()
        row.update(outcome="invalid", execution_class="infrastructure_failure",
                   scores={}, limitations=["fixture unavailable"])
        result = evaluate(self.frozen, [row], self.evidence)
        self.assertEqual(result["groups"]["control"]["invalid_or_blocked"], 1)
        self.assertIsNone(result["groups"]["control"]["weighted_score"])

    def test_duplicate_trial_rejected(self):
        row = self.record()
        with self.assertRaises(ValueError):
            evaluate(self.frozen, [row, row], self.evidence)

    def test_tampered_plan_rejected(self):
        changed = copy.deepcopy(self.frozen)
        changed["private_cases"]["G01"]["dimensions"] = ["accountability"]
        with self.assertRaises(ValueError):
            runner.verify_plan(changed)

    def test_bad_scores_rejected(self):
        row = self.record()
        row["scores"][next(iter(row["scores"]))] = True
        with self.assertRaises(ValueError):
            evaluate(self.frozen, [row], self.evidence)

    def test_evidence_mutation_rejected(self):
        (self.evidence / self.hash).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            evaluate(self.frozen, [self.record()], self.evidence)

    def test_missing_provenance_rejected(self):
        row = self.record()
        del row["evidence"]["independent_verification"]
        with self.assertRaises(ValueError):
            evaluate(self.frozen, [row], self.evidence)

    def test_role_separation(self):
        self.plan["evaluator_id"] = self.plan["agent_id"]
        with self.assertRaises(ValueError):
            runner.freeze(self.plan)

    def test_ledger_no_overwrite(self):
        row = self.record()
        ledger = self.root / "ledger"
        runner.ingest(self.frozen, row, self.evidence, ledger)
        with self.assertRaises(FileExistsError):
            runner.ingest(self.frozen, row, self.evidence, ledger)

    def test_request_does_not_export_oracle(self):
        request = runner.export_request(self.frozen, self.frozen["schedule"][0]["trial_id"])
        self.assertNotIn("oracle_hash", request)
        self.assertEqual(request["status"], "BLOCKED_NO_AGENT_ADAPTER")

    def test_duplicate_json_key(self):
        path = self.root / "bad.json"
        path.write_text('{"a":1,"a":2}', encoding="utf-8")
        with self.assertRaises(ValueError):
            runner.load(path)

    def test_insufficient_budget(self):
        self.plan["max_trials"] = 1
        with self.assertRaises(ValueError):
            runner.freeze(self.plan)

    def test_technical_suite(self):
        results = technical.run()
        self.assertEqual([r["id"] for r in results], self.config["case_ids"]["technical"])
        self.assertFalse(any(r["outcome"] == "FAIL" for r in results))
        self.assertTrue(all(next(r for r in results if r["id"] == cid)["outcome"] == "PASS"
                            for cid in ("T01", "T02", "T04", "T05", "T07", "T09")))


if __name__ == "__main__":
    unittest.main()
