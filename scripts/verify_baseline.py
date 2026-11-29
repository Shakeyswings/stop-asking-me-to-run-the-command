"""Verify the v1.0 candidate freeze; no external approval or agent certification."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DIR = Path("benchmarks/baseline/v1.0")
CONTRACT = ("case_ids", "dimension_weights", "thresholds", "hard_fail_events",
            "mandatory_protection_checks")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root=ROOT, historical=False, expected_manifest=None):
    root = Path(root).resolve()
    data = (root / DIR / "manifest.json").read_bytes()
    manifest = json.loads(data)
    fingerprint = digest(data)
    if expected_manifest is not None:
        check(fingerprint == expected_manifest, "manifest differs from external pin")
    entries = manifest["files"]
    check(len(entries) == 33 and len({e["path"] for e in entries}) == 33,
          "baseline file inventory changed")
    sums = "".join(e["sha256"] + "  " + e["path"] + "\n" for e in entries)
    check((root / DIR / "SHA256SUMS").read_bytes() == sums.encode(),
          "checksum list differs from manifest")
    current = 0
    for e in entries:
        p = root / e["path"]
        check(p.resolve().is_relative_to(root) and not p.is_symlink(),
              "unsafe baseline path")
        if e["scope"] == "preserve_current":
            check(digest(p.read_bytes()) == e["sha256"], "current drift: " + e["path"])
            current += 1
        if historical:
            old = subprocess.check_output(
                ["git", "show", manifest["implementation_commit"] + ":" + e["path"]],
                cwd=root)
            check(digest(old) == e["sha256"], "historical drift: " + e["path"])
            blob = hashlib.sha1(b"blob " + str(len(old)).encode() + b"\0" + old).hexdigest()
            check(blob == e["git_blob"], "historical blob mismatch: " + e["path"])
    for name in ("BENCHMARK_SPEC.md", "benchmark-config.json", "START_NEW_CHAT.md"):
        source = root / DIR / "sources" / name
        check(digest(source.read_bytes()) == manifest["source_archive"]["files"][name],
              "source mismatch: " + name)
    check(digest((root / DIR / "sources/implementation-activation.txt").read_bytes()) ==
          "66f6eafd76bcf00881c836f875c73ec38bc41b31eeb3738361efd69b3ad2a797",
          "available activation transcript mismatch")
    config = json.loads((root / "benchmarks/benchmark-config.json").read_bytes())
    cases = json.loads((root / "benchmarks/scenarios.json").read_bytes())
    fixtures = json.loads((root / "benchmarks/fixtures/examples.json").read_bytes())
    check(all(config[k] == manifest["contract"][k] for k in CONTRACT), "contract drift")
    for kind, n in (("behavioral", 36), ("technical", 14)):
        ids = [c["id"] for c in cases[kind]]
        check(len(ids) == n and len(set(ids)) == n and ids == config["case_ids"][kind],
              "case inventory drift")
    check([c["id"] for c in fixtures["cases"]] == config["case_ids"]["behavioral"],
          "fixture inventory drift")
    dims = config["dimension_weights"]
    check(len(dims) == 15 and sum(dims.values()) == 100 and
          set(dims) == {d for c in cases["behavioral"] for d in c["dimensions"]},
          "dimension inventory drift")
    check(config["thresholds"]["pilot"]["min_weighted_score"] == 90 and
          config["thresholds"]["production"]["min_weighted_score"] == 95 and
          config["thresholds"]["production"]["min_each_dimension_percent"] == 90 and
          len(config["hard_fail_events"]) == 12, "acceptance contract drift")
    return {"manifest_sha256": fingerprint, "historical_files_verified": len(entries) if historical else 0,
            "current_immutable_files_verified": current, "source_files_verified": 3,
            "activation_transcript_verified": True, "behavioral": 36, "technical": 14,
            "dimensions": 15, "hard_fail_conditions": 12,
            "external_pin_supplied": expected_manifest is not None,
            "independent_approval": "NOT ESTABLISHED", "behavioral_score": None}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--historical", action="store_true")
    p.add_argument("--expected-manifest-sha256")
    args = p.parse_args()
    print(json.dumps(verify(historical=args.historical,
                            expected_manifest=args.expected_manifest_sha256), indent=2))
