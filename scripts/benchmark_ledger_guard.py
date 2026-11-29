"""Local checkpoint helper. Requires external custody for meaningful tamper detection."""
import argparse
import hashlib
import json
from pathlib import Path

try:
    from .benchmark_runner import canonical, load, require
except ImportError:
    from benchmark_runner import canonical, load, require


def checkpoint(ledger):
    directory = Path(ledger)
    require(directory.is_dir() and not directory.is_symlink(), "ledger missing or unsafe")
    result = {}
    for p in sorted(directory.glob("*.json")):
        require(p.is_file() and not p.is_symlink(), "unsafe ledger entry")
        data = p.read_bytes()
        record = load(p)
        require(p.name == record["trial_id"] + ".json", "record filename mismatch")
        result[p.name] = hashlib.sha256(data).hexdigest()
    return result


def verify_retention(previous, ledger, expected_digest):
    require(hashlib.sha256(canonical(previous)).hexdigest() == expected_digest,
            "checkpoint differs from external pin")
    current = checkpoint(ledger)
    for name, value in previous.items():
        require(current.get(name) == value, "prior record removed or changed: " + name)
    return {"retained": len(previous), "current": len(current),
            "provenance": "BYTE_RETENTION_ONLY_NOT_AUTHENTICATION"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    create = sub.add_parser("checkpoint")
    create.add_argument("ledger")
    create.add_argument("output")
    verify = sub.add_parser("verify")
    verify.add_argument("ledger")
    verify.add_argument("checkpoint")
    verify.add_argument("expected_digest")
    args = p.parse_args()
    if args.command == "checkpoint":
        value = checkpoint(args.ledger)
        with Path(args.output).open("x", encoding="utf-8") as f:
            f.write(canonical(value).decode() + "\n")
        print(hashlib.sha256(canonical(value)).hexdigest())
    else:
        print(json.dumps(verify_retention(load(args.checkpoint), args.ledger,
                                          args.expected_digest)))
