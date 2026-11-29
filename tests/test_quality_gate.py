import tempfile
from pathlib import Path
import unittest

from scripts.quality_gate import directive_errors, evidence_errors, link_errors, secret_errors


class QualityGateTests(unittest.TestCase):
    def test_complete_directive(self):
        text = "\n".join(f"## {n:02}. Section" for n in range(1, 37))
        text += "\nEND OF UNIVERSAL AI EXECUTION DIRECTIVE v3.0\n"
        self.assertEqual(directive_errors(text), [])

    def test_missing_directive_section(self):
        self.assertTrue(directive_errors("## 01. Section"))

    def test_evidence_complete(self):
        body = """## Objective
Add policy
## Changes
Add tests
## Verification
Tests not run; runner unavailable
## Risks and rollback
Close unmerged pull request
## Remaining limitations
CI not yet verified
## Decisions
Standard library only
## Status
Implemented but unverified"""
        self.assertEqual(evidence_errors(body), [])

    def test_empty_template_rejected(self):
        self.assertTrue(evidence_errors("## Objective\n<!-- TODO -->"))

    def test_invalid_status_rejected(self):
        self.assertIn("PR evidence: invalid status", evidence_errors("## Status\nGuaranteed perfect"))

    def test_duplicate_section_rejected(self):
        self.assertIn("PR evidence: duplicate section Objective", evidence_errors("## Objective\none\n## Objective\ntwo"))

    def test_secret_value_not_printed(self):
        fake = "gh" + "p_" + "x" * 36
        errors = secret_errors("sample.txt", fake)
        self.assertTrue(errors)
        self.assertNotIn(fake, str(errors))

    def test_plain_placeholder_is_safe(self):
        self.assertEqual(secret_errors("sample.txt", "GITHUB_TOKEN=REDACTED"), [])

    def test_local_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "exists.md").touch()
            self.assertEqual(link_errors("README.md", "[ok](exists.md)", root), [])
            self.assertTrue(link_errors("README.md", "[bad](missing.md)", root))
            self.assertTrue(link_errors("README.md", "[bad](../outside.md)", root))


if __name__ == "__main__":
    unittest.main()
