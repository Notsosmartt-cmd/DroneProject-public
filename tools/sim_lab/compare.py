"""Compare two attempt directories and report provenance differences explicitly."""
import argparse
import json
from pathlib import Path


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def provenance_changes(left, right):
    changes = []
    for section in ("scenario", "assets", "runtime"):
        before, after = left[section], right[section]
        for key in sorted(set(before) | set(after)):
            if before.get(key) != after.get(key):
                changes.append(f"{section}.{key}")
    for field in ("commit", "dry_run", "camera", "target_height_m"):
        if left.get(field) != right.get(field):
            changes.append(field)
    return changes


def outcome(directory):
    attempt = directory / "attempt.json"
    score = directory / "score.json"
    status = read_json(attempt) if attempt.is_file() else {"status": "no attempt record"}
    return {"path": str(directory), "attempt": status, "score": read_json(score) if score.is_file() else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("--allow-change", action="append", default=[])
    args = parser.parse_args()
    left = read_json(args.left / "manifest.json")
    right = read_json(args.right / "manifest.json")
    changes = provenance_changes(left, right)
    unexpected = sorted(set(changes) - set(args.allow_change))
    print(json.dumps({"matched": not unexpected, "changes": changes, "unexpected": unexpected,
                      "left": outcome(args.left), "right": outcome(args.right)}, indent=2))
    return 1 if unexpected else 0


if __name__ == "__main__":
    raise SystemExit(main())
