"""Dependency-free, deliberately limited repository quality checks."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md", "AGENTS.md", "LICENSE", "SECURITY.md", "CONTRIBUTING.md",
    "CHANGELOG.md", ".github/copilot-instructions.md",
    ".github/pull_request_template.md", ".github/workflows/quality-gate.yml",
    "audits/failure-modes.md", "audits/stress-tests.md", "audits/evaluation-rubric.md",
    "docs/execution-standard.md", "docs/verification-standard.md",
    "docs/incident-response.md", "scripts/quality_gate.py", "tests/test_quality_gate.py",
)
FIELDS = ("Objective", "Changes", "Verification", "Risks and rollback",
          "Remaining limitations", "Decisions", "Status")
STATUSES = {"Verified complete", "Implemented but unverified", "Partial", "Blocked", "Failed"}
SECRET_PATTERNS = (
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b"),
    re.compile(r"\b\d{8,12}:[A-Za-z0-9_-]{35,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
)
LINK = re.compile(r"\[[^\]\n]+\]\(([^)\s]+)\)")


def directive_errors(content):
    headings = re.findall(r"^## (\d{2})\.", content, re.M)
    errors = []
    if headings != [f"{n:02}" for n in range(1, 37)]:
        errors.append("AGENTS.md: expected numbered sections 01 through 36 in order")
    if not content.rstrip().endswith("END OF UNIVERSAL AI EXECUTION DIRECTIVE v3.0"):
        errors.append("AGENTS.md: missing v3.0 end marker")
    return errors


def evidence_errors(body):
    body = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    headings = list(re.finditer(r"^## ([^\n]+)\s*$", body, re.M))
    sections = {}
    errors = []
    for i, heading in enumerate(headings):
        name = heading.group(1).strip()
        end = headings[i+1].start() if i+1 < len(headings) else len(body)
        if name in sections:
            errors.append(f"PR evidence: duplicate section {name}")
        sections[name] = body[heading.end():end].strip()
    for field in FIELDS:
        value = sections.get(field, "")
        if not value or value.lower() in {"todo", "tbd", "placeholder", "n/a", "none", "-"}:
            errors.append(f"PR evidence: missing substantive {field}")
    if sections.get("Status") not in STATUSES:
        errors.append("PR evidence: invalid status")
    return errors


def secret_errors(path, content):
    if any(pattern.search(content) for pattern in SECRET_PATTERNS):
        return [f"{path}: possible credential detected (value withheld)"]
    return []


def link_errors(path, content, root):
    errors = []
    for match in LINK.finditer(content):
        target = match.group(1)
        if target.startswith(("#", "https://", "http://", "mailto:")):
            continue
        resolved = (root / path).parent / target.split("#", 1)[0]
        if not resolved.resolve().is_relative_to(root.resolve()) or not resolved.exists():
            errors.append(f"{path}: missing or outside-repository local link")
    return errors


def repository_errors(root):
    errors = [f"Missing required file: {p}" for p in REQUIRED if not (root / p).is_file()]
    if (root / "AGENTS.md").is_file():
        errors.extend(directive_errors((root / "AGENTS.md").read_text(encoding="utf-8")))
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    for path in filter(None, paths):
        file = root / path
        if not file.is_file() or file.is_symlink():
            continue
        try:
            content = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        errors.extend(secret_errors(path, content))
        if file.suffix == ".md":
            errors.extend(link_errors(path, content, root))
    return errors


def main():
    errors = repository_errors(ROOT)
    if os.environ.get("GITHUB_EVENT_NAME") == "pull_request":
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        errors.extend(evidence_errors(event["pull_request"].get("body")))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Quality gate passed: structure, local links, limited credential patterns, applicable PR fields.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
