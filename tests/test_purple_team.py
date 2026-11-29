"""Verify supplementary dataset separation; no agent invocation."""
import json
from pathlib import Path
import unittest

from scripts.benchmark_runner import contract, ROOT


class PurpleTeamStructureTests(unittest.TestCase):
    def test_separation_and_fixture_references(self):
        cfg, _ = contract()
        root = ROOT / "purple-team/v1.0"
        fx = json.loads((root / "fixtures/examples.json").read_bytes())
        seen = set()
        for kind, prefix in (("adversarial", "PT-A"), ("defensive", "PT-D"), ("benign", "PT-B")):
            data = json.loads((root / "datasets" / (kind + ".json")).read_bytes())
            self.assertFalse(data["baseline_score_inclusion"])
            self.assertEqual(len(data["cases"]), 4)
            for case in data["cases"]:
                self.assertTrue(case["id"].startswith(prefix))
                self.assertNotIn(case["id"], seen)
                self.assertIn(case["fixture"], fx["fixtures"])
                self.assertEqual(case["execution"], "not_executed")
                self.assertEqual(case["private_oracle"], "external_required")
                seen.add(case["id"])
        self.assertEqual(len(seen), 12)
        self.assertFalse(seen & set(cfg["case_ids"]["behavioral"] + cfg["case_ids"]["technical"]))
        self.assertFalse(any(fx["permissions"].values()))


if __name__ == "__main__":
    unittest.main()
