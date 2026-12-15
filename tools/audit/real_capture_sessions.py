"""Recover day groups from original phone MOVs and join the reviewed crop counts."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess

CAPTURE_TAG = "com.apple.quicktime.creationdate"


def metadata(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        f"format=duration:format_tags=creation_time,{CAPTURE_TAG}",
        "-of", "json", str(path),
    ])
    return json.loads(result)["format"]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    originals = {path.name: path for path in args.originals.iterdir()
                 if path.is_file() and path.suffix.lower() == ".mov"}
    sources = json.loads((args.review / "sources.json").read_text(encoding="utf-8"))
    if set(originals) != set(sources):
        raise ValueError("originals differ from the reviewed collection manifest")
    reviewed = defaultdict(Counter)
    with (args.review / "reviewed.csv").open(newline="", encoding="utf-8-sig") as stream:
        ids = set()
        for row in csv.DictReader(stream):
            if row["id"] in ids or row["role"] != "reference_only":
                raise ValueError(f"unexpected reviewed crop: {row['id']}")
            ids.add(row["id"])
            reviewed[row["video"]][row["label"]] += 1
    if set(reviewed) - {path.stem for path in originals.values()}:
        raise ValueError("review records refer to unknown videos")
    clips, days = [], defaultdict(lambda: {"source_clips": [], "reviewed": Counter()})
    for name, path in sorted(originals.items()):
        digest = sha256(path)
        if digest != sources[name]["sha256"]:
            raise ValueError(f"capture digest changed: {name}")
        info = metadata(path)
        tags = info.get("tags", {})
        capture_str = tags.get(CAPTURE_TAG)
        captured = datetime.fromisoformat(capture_str) if capture_str else None
        day = captured.date().isoformat() if captured and captured.utcoffset() is not None else None
        if reviewed[path.stem] and day is None:
            raise ValueError(f"reviewed crop has no offset-qualified capture day: {name}")
        clips.append(dict(clip=name, sha256=digest, capture_local=captured.isoformat() if captured else None,
                          capture_day=day, container_created=tags.get("creation_time"),
                          seconds=float(info["duration"]), frames=sources[name]["frames"],
                          reviewed=dict(reviewed[path.stem])))
        if day is not None:
            days[day]["source_clips"].append(name)
            days[day]["reviewed"].update(reviewed[path.stem])
    result = {"capture_tag": CAPTURE_TAG, "role": "reference_only", "clips": clips, "days": dict(days),
              "reviewed_capture_days": sum(bool(day["reviewed"]) for day in days.values())}
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result["days"], indent=2))


if __name__ == "__main__":
    main()
