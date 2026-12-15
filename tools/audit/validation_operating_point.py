"""Try a validation-only false-accept ceiling on saved v3.5 checkpoints."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scoreboard


def rows_in(crops, split):
    with (crops / "index.csv").open(newline="", encoding="utf-8-sig") as stream:
        return [row for row in csv.DictReader(stream) if row["file"] and row["split"] == split]


def threshold_for_cap(negative, cap):
    """Lowest cutoff with at most floor(cap * n) accepted negatives, including ties."""
    if not len(negative) or not 0 <= cap < 1:
        raise ValueError("need negative validation examples and a cap below 1")
    descending = np.sort(np.asarray(negative, dtype=np.float64))[::-1]
    return math.nextafter(float(descending[math.floor(cap * len(descending))]), math.inf)


def acceptance(scores, labels, threshold):
    accepted = scores >= threshold
    out = {}
    for name, mask in (("target", labels == "target"), ("other", labels == "not_target"),
                       ("ambiguous", labels == "cant_tell"), ("all_negative", labels != "target")):
        out[name] = {"n": int(mask.sum()), "accepted": int(accepted[mask].sum())}
    return out


def get_scores(model, crops, split, size, rows):
    paths = [crops / split / row["label"] / row["file"] for row in rows]
    probabilities, _, _ = scoreboard.probs(model, paths, size)
    return np.asarray(probabilities, dtype=np.float64)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entry", help="saved scoreboard entry")
    parser.add_argument("pilot_test", type=Path, help="frozen pilot crop directory")
    parser.add_argument("output", type=Path)
    parser.add_argument("--cap", type=float, default=0.02)
    args = parser.parse_args()
    from ultralytics import YOLO

    tests = {"pilot test": args.pilot_test, "v3.2 test": scoreboard.SPLITS["v3.2 test"]}
    test_rows = {name: rows_in(path, "test") for name, path in tests.items()}
    saved = json.loads((scoreboard.OUT / args.entry / "scoreboard.json").read_text(encoding="utf-8"))
    args.output.mkdir()
    report = dict(entry=args.entry, cap=args.cap, seeds=[])
    with (args.output / "probabilities.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["seed", "split", "scene", "still", "file", "label", "target_probability"])
        for seed, weights, size, val in scoreboard.models(args.entry):
            model = YOLO(str(weights))
            validation = rows_in(val, "val")
            labels = np.array([row["label"] for row in validation])
            scenes = np.array([row["scene"] for row in validation])
            values = get_scores(model, val, "val", size, validation)
            cutoff = threshold_for_cap(values[labels != "target"], args.cap)
            old = float(saved[str(seed)]["threshold"])
            event = dict(seed=seed, weights_sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),
                         validation_path=str(val), validation_counts=dict(Counter(labels)),
                         saved_threshold=old, capped_threshold=cutoff,
                         omit_scene_thresholds={name: threshold_for_cap(
                             values[(labels != "target") & (scenes != name)], args.cap)
                             for name in sorted(set(scenes))},
                         scores={"validation": {"saved": acceptance(values, labels, old),
                                                 "capped": acceptance(values, labels, cutoff)}})
            for row, value in zip(validation, values, strict=True):
                writer.writerow([seed, "validation", row["scene"], row["still"], row["file"], row["label"], value])
            for name, directory in tests.items():
                rows = test_rows[name]
                truth = np.array([row["label"] for row in rows])
                probs = get_scores(model, directory, "test", size, rows)
                for row, value in zip(rows, probs, strict=True):
                    writer.writerow([seed, name, row["scene"], row["still"], row["file"], row["label"], value])
                event["scores"][name] = {"saved": acceptance(probs, truth, old),
                                         "capped": acceptance(probs, truth, cutoff)}
            report["seeds"].append(event)
            print(seed, "saved", old, "cap", round(cutoff, 5), "pilot", event["scores"]["pilot test"], flush=True)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
