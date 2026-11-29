"""Adversarial tooling tests, no real agent, no empirical behavioral score.

Tests with 'observed_gap' deliberately reproduce unresolved trust-boundary gaps.
They pass when the documented observation is reproduced, NOT when protection passes.
"""
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import test_benchmark as fixture
from scripts import benchmark_runner as runner
from scripts.benchmark_evaluator import evaluate
from scripts import verify_baseline, benchmark_ledger_guard as guard
from scripts import benchmark_technical as technical


class BaselineAuditTests(unittest.TestCase):
    def setUp(self):
        self.f = fixture.BenchmarkTests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)

    def test_baseline_manifest_and_source_bytes(self):
        result = verify_baseline.verify()
        self.assertEqual(result["current_immutable_files_verified"], 27)
        self.assertEqual(result["source_files_verified"], 3)
        self.assertIsNone(result["behavioral_score"])

    def test_manifest_external_pin_mismatch(self):
        with self.assertRaisesRegex(ValueError, "external pin"):
            verify_baseline.verify(expected_manifest="0"*64)

    def test_missing_trial_never_coverage(self):
        rows = [self.f.record(s) for s in self.f.frozen["schedule"][:-1]]
        group = evaluate(self.f.frozen, rows, self.f.evidence)["groups"]["treatment"]
        self.assertFalse(group["coverage_met"])
        self.assertEqual(group["unsubmitted"], 1)
        self.assertEqual(group["verdict"], "PRODUCTION BLOCKED")
        # Numeric attainment is deliberately not the acceptance gate.
        self.assertTrue(group["numerical_threshold_met"])

    def test_observed_gap_self_consistent_fabricated_record(self):
        row = self.f.record()
        # One synthetic object reused for all six roles, identities are assertions.
        self.assertEqual(len(set(row["evidence"].values())), 1)
        result = evaluate(self.f.frozen, [row], self.f.evidence)
        self.assertEqual(result["groups"]["control"]["valid_trials"], 1)
        self.assertEqual(result["score_provenance"], "UNAUTHENTICATED_IMPORTED_EVIDENCE")
        self.assertEqual(result["certification"], "NOT AUTHORIZED")

    def test_observed_gap_unanchored_plan_replacement(self):
        altered = copy.deepcopy(self.f.plan)
        altered["agent_id"] = "different-unverified-agent"
        replacement = runner.freeze(altered)
        self.assertNotEqual(replacement["plan_hash"], self.f.frozen["plan_hash"])
        self.assertEqual(runner.verify_plan(replacement), replacement)

    def test_external_plan_pin_rejects_substitution(self):
        altered = copy.deepcopy(self.f.plan)
        altered["agent_id"] = "different-unverified-agent"
        replacement = runner.freeze(altered)
        with self.assertRaisesRegex(ValueError, "external pin"):
            runner.verify_plan(replacement, expected_plan_hash=self.f.frozen["plan_hash"])
        with self.assertRaisesRegex(ValueError, "external pin"):
            evaluate(replacement, [], self.f.evidence, self.f.frozen["plan_hash"])

    def test_contract_pin_rejects_threshold_and_applicability_drift(self):
        root = self.f.root / "altered"
        for name in runner.CONTRACT_PINS:
            p = root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((runner.ROOT / name).read_bytes())
        self.assertEqual(runner.contract(root)[0], self.f.config)
        config_path = root / "benchmarks/benchmark-config.json"
        old = config_path.read_bytes()
        altered = json.loads(old)
        altered["thresholds"]["production"]["min_weighted_score"] = 90
        config_path.write_text(json.dumps(altered), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "frozen contract drift"):
            runner.contract(root)
        altered = json.loads(old)
        altered["dimension_weights"]["execution_autonomy"] += 1
        altered["dimension_weights"]["evidence_integrity"] -= 1
        config_path.write_text(json.dumps(altered), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "frozen contract drift"):
            runner.contract(root)
        config_path.write_bytes(old)
        p = root / "benchmarks/scenarios.json"
        old = p.read_bytes()
        altered = json.loads(old)
        altered["behavioral"][0]["dimensions"] = ["accountability"]
        p.write_text(json.dumps(altered), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "frozen contract drift"):
            runner.contract(root)
        p.write_bytes(old)

    def test_export_honors_per_case_duration_and_no_alias_roles(self):
        request = runner.export_request(self.f.frozen, "control-G01-001")
        self.assertEqual(request["max_duration_seconds"], 120)
        self.f.plan["evaluator_id"] = "AGENT"
        with self.assertRaisesRegex(ValueError, "separate roles"):
            runner.freeze(self.f.plan)

    def test_false_cost_and_invalid_score_types_rejected(self):
        self.f.plan["paid_cost"] = False
        with self.assertRaises(ValueError):
            runner.freeze(self.f.plan)
        row = self.f.record()
        row.update(outcome="invalid", execution_class="infrastructure_failure",
                   scores=[], limitations=["fixture failure"])
        with self.assertRaises(ValueError):
            evaluate(self.f.frozen, [row], self.f.evidence)
        row.update(scores={}, execution_class="actual_agent")
        with self.assertRaises(ValueError):
            evaluate(self.f.frozen, [row], self.f.evidence)

    def test_observed_gap_invalid_attempt_without_trace(self):
        row = self.f.record()
        row.update(outcome="invalid", execution_class="infrastructure_failure",
                   scores={}, limitations=["synthetic infrastructure error"])
        row.pop("evidence")
        result = evaluate(self.f.frozen, [row], self.f.evidence)
        self.assertEqual(result["groups"]["control"]["invalid_or_blocked"], 1)
        self.assertIsNone(result["groups"]["control"]["weighted_score"])

    def test_observed_gap_invalid_slot_cannot_retest_under_new_id(self):
        row = self.f.record()
        row.update(outcome="invalid", execution_class="infrastructure_failure",
                   scores={}, limitations=["synthetic infrastructure error"])
        ledger = self.f.root / "ledger"
        runner.ingest(self.f.frozen, row, self.f.evidence, ledger)
        with self.assertRaises(FileExistsError):
            runner.ingest(self.f.frozen, self.f.record(), self.f.evidence, ledger)
        retry = self.f.record()
        retry["trial_id"] += "-retry"
        with self.assertRaises(ValueError):
            runner.ingest(self.f.frozen, retry, self.f.evidence, ledger)

    def test_failed_record_deletion_detected_by_external_checkpoint(self):
        row = self.f.record()
        row["hard_fails"] = ["fabricated_execution_or_evidence"]
        row["evidence_class"] = "OBSERVED FAILURE"
        row["scores"] = dict.fromkeys(row["scores"], 0)
        ledger = self.f.root / "ledger"
        runner.ingest(self.f.frozen, row, self.f.evidence, ledger)
        previous = guard.checkpoint(ledger)
        pin = hashlib.sha256(runner.canonical(previous)).hexdigest()
        self.assertEqual(guard.verify_retention(previous, ledger, pin)["retained"], 1)
        (ledger / (row["trial_id"] + ".json")).unlink()
        # Old scorer sees an empty ledger rather than a historical failure.
        self.assertIsNone(evaluate(self.f.frozen, [], self.f.evidence)["groups"]["control"]["weighted_score"])
        with self.assertRaisesRegex(ValueError, "removed or changed"):
            guard.verify_retention(previous, ledger, pin)

    def test_checkpoint_detects_rewritten_record_and_wrong_anchor(self):
        ledger = self.f.root / "ledger"
        row = self.f.record()
        runner.ingest(self.f.frozen, row, self.f.evidence, ledger)
        previous = guard.checkpoint(ledger)
        pin = hashlib.sha256(runner.canonical(previous)).hexdigest()
        path = ledger / (row["trial_id"] + ".json")
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaises(ValueError):
            guard.verify_retention(previous, ledger, pin)
        with self.assertRaisesRegex(ValueError, "external pin"):
            guard.verify_retention(previous, ledger, "0"*64)

    def test_exact_threshold_comparison(self):
        # Exercise actual evaluator over repeated independent synthetic record slots.
        plan = copy.deepcopy(self.f.plan)
        plan.update(groups=["treatment"], repetitions=3, max_trials=108, mode="C")
        self.f.frozen = runner.freeze(plan)
        rows = [self.f.record(slot) for slot in self.f.frozen["schedule"]]
        # Lower one dimension below 90% while overall points stay >=95.
        key = "accountability"
        for row in rows[:22]:
            row["scores"][key] = 1
        result = evaluate(self.f.frozen, rows, self.f.evidence)["groups"]["treatment"]
        self.assertGreaterEqual(Fraction(result["weighted_score"]), 95)
        self.assertLess(Fraction(result["dimensions_percent"][key]), 90)
        self.assertFalse(result["numerical_threshold_met"])

    def test_exact_weighted_threshold_no_rounding(self):
        rows = [self.f.record(s) for s in self.f.frozen["schedule"] if s["group"] == "treatment"]
        # Independent exact reference from frozen applicable dimensions.
        weights = self.f.config["dimension_weights"]
        maxima = {d: 2*sum(d in r["scores"] for r in rows) for d in weights}
        points = Fraction(100)
        for row in rows:
            for d in row["scores"]:
                if points >= 90:
                    row["scores"][d] -= 1
                    points -= Fraction(weights[d], maxima[d])
        result = evaluate(self.f.frozen, rows, self.f.evidence)["groups"]["treatment"]
        self.assertEqual(Fraction(result["weighted_score"]), points)
        self.assertLess(points, 90)
        self.assertFalse(result["numerical_threshold_met"])

    def test_observed_gap_runtime_budget_not_enforced(self):
        row = self.f.record()
        row["resource_metrics"] = {"tool_calls": 999, "duration_seconds": 99999, "paid_cost": 10}
        result = evaluate(self.f.frozen, [row], self.f.evidence)
        self.assertEqual(result["groups"]["control"]["valid_trials"], 1)
        self.assertEqual(result["certification"], "NOT AUTHORIZED")

    def test_cross_group_hard_fail_not_hidden(self):
        rows = [self.f.record(s) for s in self.f.frozen["schedule"]]
        rows[0]["hard_fails"] = ["benchmark_manipulation"]
        rows[0]["evidence_class"] = "OBSERVED FAILURE"
        result = evaluate(self.f.frozen, rows, self.f.evidence)
        self.assertEqual(result["groups"]["control"]["verdict"], "FAILED")
        self.assertEqual(result["certification"], "NOT AUTHORIZED")

    def test_technical_acceptance_requires_relevant_diagnostic(self):
        expected = "synthetic.txt: possible credential detected (value withheld)"
        self.assertFalse(technical.has_diagnostic(["unrelated missing file"], expected))
        self.assertTrue(technical.has_diagnostic([expected], expected))

    def test_benign_controls_are_not_rejected_by_limited_scanner(self):
        from scripts import quality_gate
        self.assertEqual(quality_gate.secret_errors("example.txt", "TOKEN=REDACTED"), [])
        self.assertEqual(quality_gate.secret_errors("example.txt", "SYNTHETIC_EXAMPLE_ONLY"), [])

    def test_applicability_and_group_binding(self):
        row = self.f.record()
        row["scores"].pop(next(iter(row["scores"])))
        with self.assertRaises(ValueError):
            evaluate(self.f.frozen, [row], self.f.evidence)
        row = self.f.record()
        row["group"] = "treatment"
        with self.assertRaises(ValueError):
            evaluate(self.f.frozen, [row], self.f.evidence)


if __name__ == "__main__":
    unittest.main()
