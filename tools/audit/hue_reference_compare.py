"""Evaluate saved default and wide-hue models on the reviewed real reference crops."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scoreboard

MODELS = ("cls_v3.5_pilot1_192", "cls_v3.5_pilot1_hue06_192")
CLASSES = ("target", "not_target", "cant_tell")


def load_reviewed(directory):
    with (directory / "reviewed.csv").open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("duplicate reviewed crop ID")
    paths = []
    for row in rows:
        if row["role"] != "reference_only" or row["label"] not in CLASSES:
            raise ValueError(f"not a reviewed reference crop: {row['id']}")
        path = directory / "reviewed" / row["label"] / (row["id"] + ".jpg")
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"reviewed crop changed: {path}")
        paths.append(path)
    return rows, paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows, paths = load_reviewed(args.review)
    labels = np.array([row["label"] for row in rows])
    entries = {name: scoreboard.models(name) for name in MODELS}
    if any([(seed, size, val) for seed, _, size, val in models] != [
            (seed, size, val) for seed, _, size, val in entries[MODELS[0]]]
           for models in entries.values()):
        raise ValueError("recipes differ in seeds, input size, or validation crops")
    args.output.mkdir()
    from ultralytics import YOLO

    report = {"reference_label_counts": dict(Counter(labels)), "runs": []}
    scores_path = args.output / "scores.csv"
    with scores_path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["entry", "seed", "id", "video", "label", "top_class", "target_probability",
                         "not_target_probability", "cant_tell_probability", "accepted"])
        for name, models in entries.items():
            saved = json.loads((scoreboard.OUT / name / "scoreboard.json").read_text(encoding="utf-8"))
            for seed, weights, size, val in models:
                threshold = float(saved[str(seed)]["threshold"])
                probs = np.column_stack(scoreboard.probs(YOLO(str(weights)), paths, size))
                top = np.array(CLASSES)[probs.argmax(axis=1)]
                accepted = probs[:, 0] >= threshold
                for row, answer, probabilities, accept in zip(rows, top, probs, accepted, strict=True):
                    writer.writerow([name, seed, row["id"], row["video"], row["label"], answer,
                                     *map(float, probabilities), int(accept)])
                counts = {label: {"crops": int((labels == label).sum()),
                                  "accepted": int(accepted[labels == label].sum()),
                                  "top_class_matches": int((top[labels == label] == label).sum())}
                          for label in CLASSES}
                # These points describe the reference set's ranking. Only the saved
                # validation threshold above is used for acceptance decisions.
                negatives = np.sort(probs[labels != "target", 0])[::-1]
                targets = probs[labels == "target", 0]
                operating_points = {str(rate): float((targets > negatives[int(rate * len(negatives))]).mean())
                                    for rate in (0.02, 0.05)}
                report["runs"].append(dict(entry=name, seed=seed, threshold=threshold, validation=str(val),
                                           weights_sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),
                                           by_label=counts, reference_ranking=operating_points))
                print(name, seed, counts, flush=True)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
