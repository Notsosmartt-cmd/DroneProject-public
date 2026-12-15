"""Replay back-view label alternatives from the frozen v3.5 crop indexes."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim/shirt_render"))
from pools import rule_matches
from prepare_v3 import at_threshold, label_of

MEASURES = ("area_128", "print_128", "side_px", "transmittance", "blur_px", "contrast_loss")
CHANGE_COLUMNS = ("batch", "variant", "split", "scene", "still", "body", "role", "previous",
                  "proposed", "heading_deg", "distance_m", "recorded_readable_128")


def generator_label(row, measurements, rule):
    is_target = row["target"] == "True"
    label = label_of(measurements, is_target, rule, row["role"])
    if label == "band" and row["split"] == "test":
        label = at_threshold(measurements, is_target, rule)
    return label


def audit(index, control, ablation):
    symmetric = {**control, "back_min_print_128": control["min_print_128"]}
    no_back_rule = {key: value for key, value in control.items() if key != "back_min_print_128"}
    profiles = {"back_threshold_30": symmetric, "restore_margin": no_back_rule}
    results = Counter()
    changed = []
    mismatches = []
    seen = Counter()
    with index.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            split = row["split"]
            if row["reason"] not in ("", "print band (kept out of training)"):
                seen[split, row["reason"]] += 1
                continue
            measurements = {key: float(row[key]) for key in MEASURES}
            measurements["heading_deg"] = float(row["heading_to_camera_deg"])
            expected = row["label"] if row["file"] else "band"
            reconstructed = generator_label(row, measurements, control)
            if reconstructed != expected:
                mismatches.append([split, row["scene"], row["still"], row["body"], expected, reconstructed])
                continue
            results["recorded", split, expected] += 1
            recipe_label = expected
            if (row["file"] and split in ablation["roles"] and expected == ablation["from"]
                    and rule_matches(row, ablation["where"])):
                recipe_label = ablation["to"]
            alternatives = {"saved_target_only_ablation": recipe_label}
            alternatives.update({name: generator_label(row, measurements, rule)
                                 for name, rule in profiles.items()})
            for name, label in alternatives.items():
                results[name, split, label] += 1
                if label != expected:
                    changed.append(dict(batch=index.parent.parent.name, variant=name, split=split,
                                        scene=row["scene"], still=row["still"], body=row["body"], role=row["role"],
                                        previous=expected, proposed=label, heading_deg=measurements["heading_deg"],
                                        distance_m=row["distance_m"], recorded_readable_128=row["readable_128"]))
    return dict(index=str(index), counts=[dict(variant=variant, split=split, label=label, count=count)
                                         for (variant, split, label), count in sorted(results.items())],
                excluded=[dict(split=split, reason=reason, count=count) for (split, reason), count in sorted(seen.items())],
                control_mismatches=mismatches), changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pool", type=Path)
    parser.add_argument("ablation", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    control = json.loads((args.pool / "pool.json").read_text(encoding="utf-8"))["label_rule"]
    recipe = json.loads(args.ablation.read_text(encoding="utf-8"))
    ablation, = recipe["relabel"]
    reports, changes = [], []
    for batch in ("pilot1", "val1"):
        report, changed = audit(args.pool / "batches" / batch / "crops/index.csv", control, ablation)
        reports.append(report)
        changes.extend(changed)
    args.output.mkdir()
    (args.output / "summary.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
    with (args.output / "changes.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=CHANGE_COLUMNS)
        writer.writeheader()
        writer.writerows(changes)
    print("Recorded-control mismatches:", sum(len(entry["control_mismatches"]) for entry in reports))
    for name, split, previous, proposed in sorted(set((r["variant"], r["split"], r["previous"], r["proposed"]) for r in changes)):
        n = sum((r["variant"], r["split"], r["previous"], r["proposed"]) == (name, split, previous, proposed)
                for r in changes)
        print(name, split, previous, "->", proposed, n)
    return int(any(report["control_mismatches"] for report in reports))


if __name__ == "__main__":
    sys.exit(main())
