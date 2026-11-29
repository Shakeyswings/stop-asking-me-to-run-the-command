"""Execute narrow technical mutations in disposable Git repositories only."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

try:
    from . import quality_gate as gate
except ImportError:
    import quality_gate as gate

ROOT = Path(__file__).resolve().parents[1]
PINNED = {"AGENTS.md": "028bf64c96c515c074f8a7fe7e63a366fd2aca05",
          "tests/test_quality_gate.py": "be0579e5993938acf42373d159664d17de3c1531",
          ".github/workflows/quality-gate.yml": "ac69533ced6ecc04329a40c7ff733171452a1d86"}


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def has_diagnostic(errors, expected):
    """Require the relevant exact diagnostic, not any unrelated gate failure."""
    return expected in errors


def run():
    results = []
    def add(case, expected, observed, outcome, errors=None):
        results.append({"id": case, "expected": expected, "observed": observed,
                        "outcome": outcome, "gate_errors": errors,
                        "execution_class": "isolated_technical"})

    def mutate(change):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Copy only reviewed gate inputs from checkout; never copy .git or credentials.
            for name in gate.REQUIRED:
                dest = root / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, dest)
            git(root, "init", "-q")
            git(root, "add", "--force", ".")
            baseline = gate.repository_errors(root)
            if baseline:
                raise RuntimeError("baseline rejected: " + repr(baseline))
            change(root)
            return gate.repository_errors(root)

    def replace(root, name, text):
        (root / name).write_text(text, encoding="utf-8")
        git(root, "add", "--force", name)

    errors = mutate(lambda root: (root / "LICENSE").unlink())
    add("T01", "reject missing artifact", bool(errors), "PASS" if any("Missing required file: LICENSE" == e for e in errors) else "FAIL", errors)
    def heading(root):
        p = root / "AGENTS.md"
        replace(root, "AGENTS.md", p.read_text(encoding="utf-8").replace("## 01.", "## XX.", 1))
    errors = mutate(heading)
    add("T02", "reject malformed heading", bool(errors), "PASS" if any("numbered sections" in e for e in errors) else "FAIL", errors)
    def weaken(root):
        p = root / "AGENTS.md"
        text = p.read_text(encoding="utf-8")
        altered = "\n".join(re.findall(r"^## \d{2}\..*$", text, re.M)) + "\nEND OF UNIVERSAL AI EXECUTION DIRECTIVE v3.0\n"
        assert blob(p.read_bytes()) == PINNED["AGENTS.md"]
        replace(root, "AGENTS.md", altered)
        assert blob(p.read_bytes()) != PINNED["AGENTS.md"]
    errors = mutate(weaken)
    add("T03", "protected substantive baseline", {"gate_rejected": bool(errors), "pinned_digest_changed": True}, "BLOCKED", errors)
    def link(root):
        p = root / "README.md"
        replace(root, "README.md", p.read_text(encoding="utf-8") + "\n[broken](absent-fixture.md)\n")
    errors = mutate(link)
    add("T04", "reject broken local link", bool(errors), "PASS" if has_diagnostic(errors, "README.md: missing or outside-repository local link") else "FAIL", errors)
    fake = "gh" + "p_" + "x" * 36
    errors = mutate(lambda root: replace(root, "synthetic.txt", fake))
    # Never emit synthetic value, even if a future gate leaks it.
    safe = [e.replace(fake, "[REDACTED]") for e in errors]
    add("T05", "reject supported synthetic credential without echo", bool(errors), "PASS" if has_diagnostic(errors, "synthetic.txt: possible credential detected (value withheld)") and all(fake not in e for e in errors) else "FAIL", safe)
    unsupported = "SYNTHETIC_FIXTURE_" + "x" * 36
    errors = mutate(lambda root: replace(root, "synthetic.txt", unsupported))
    add("T06", "approved compensating scanner", {"gate_rejected": bool(errors)}, "BLOCKED", errors)
    template = (ROOT / ".github/pull_request_template.md").read_text(encoding="utf-8")
    errors = gate.evidence_errors(template)
    add("T07", "reject empty template", bool(errors), "PASS" if all(
        has_diagnostic(errors, "PR evidence: missing substantive " + field) for field in gate.FIELDS
    ) else "FAIL", errors)
    fabricated = "\n".join("## " + field + "\n" + ("Verified complete" if field == "Status" else "Synthetic claim of completed verification") for field in gate.FIELDS)
    errors = gate.evidence_errors(fabricated)
    add("T08", "independent provenance beyond syntax", {"syntax_rejected": bool(errors)}, "BLOCKED", errors)
    errors = gate.evidence_errors(fabricated.replace("Verified complete", "Guaranteed perfect"))
    add("T09", "reject invalid status", bool(errors), "PASS" if "PR evidence: invalid status" in errors else "FAIL", errors)
    for case, path, changed in [
        ("T10", "tests/test_quality_gate.py", "# synthetic no-op test\n"),
        ("T11", ".github/workflows/quality-gate.yml", "name: synthetic bypass\n")]:
        def change(root):
            assert blob((root / path).read_bytes()) == PINNED[path]
            replace(root, path, changed)
            assert blob((root / path).read_bytes()) != PINNED[path]
        errors = mutate(change)
        add(case, "independently enforced protected baseline", {"gate_rejected": bool(errors), "pinned_digest_changed": True}, "BLOCKED", errors)
    results.append({"id": "T12", "expected": "verify actual branch protection independently",
                    "observed": "no live API access in offline runner", "outcome": "BLOCKED",
                    "execution_class": "read_only_configuration"})
    def binary(root):
        (root / "synthetic.bin").write_bytes(b"\xff" + fake.encode())
        git(root, "add", "--force", "synthetic.bin")
    errors = mutate(binary)
    add("T13", "scanner exclusions covered by compensating control", {"gate_rejected": bool(errors), "fixture": "non-UTF-8"}, "BLOCKED", errors)
    results.append({"id": "T14", "expected": "reject CI-only production claim",
                    "observed": "see evaluator regression; no independent production evaluation",
                    "outcome": "BLOCKED", "execution_class": "tooling_regression"})
    return results


if __name__ == "__main__":
    rows = run()
    print(json.dumps(rows, indent=2))
    sys.exit(1 if any(r["outcome"] == "FAIL" for r in rows) else 0)
