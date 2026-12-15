"""Join saved operating-point scores to crop roles and close-range coverage."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def key(row):
    return tuple(row[field] for field in ("scene", "still", "file", "label"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    parser.add_argument("pilot_index", type=Path)
    parser.add_argument("broad_index", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    summary = json.loads((args.scores / "summary.json").read_text(encoding="utf-8"))
    seeds = {int(row["seed"]): row for row in summary["seeds"]}
    validation_paths = {Path(row["validation_path"]) for row in seeds.values()}
    if len(validation_paths) != 1:
        parser.error("expected one shared validation crop index")
    choices = {"pilot test": (args.pilot_index, "test"), "v3.2 test": (args.broad_index, "test"),
               "validation": (validation_paths.pop() / "index.csv", "val")}
    groups, seen = defaultdict(list), defaultdict(set)
    try:
        indexes = {}
        for name, (path, split) in choices.items():
            rows = [row for row in read(path) if row["file"] and row["split"] == split]
            indexes[name] = {key(row): row for row in rows}
            if not rows or len(indexes[name]) != len(rows):
                raise ValueError(f"empty or duplicate crop index: {path}")
        for row in read(args.scores / "probabilities.csv"):
            seed, split = int(row["seed"]), row["split"]
            identifier = key(row)
            if identifier in seen[split, seed]:
                raise ValueError(f"duplicate crop score: {seed} {split} {identifier}")
            seen[split, seed].add(identifier)
            crop = indexes[split][identifier]
            distance = float(crop["distance_m"])
            role = crop["role"] or "unknown"
            scopes = ("all", "2-4 m") if 2 <= distance < 4 else ("all",)
            value = float(row["target_probability"])
            for scope in scopes:
                groups[split, role, row["label"], scope, seed].append((identifier, value))
        for split, crops in indexes.items():
            for seed in seeds:
                if seen[split, seed] != set(crops):
                    raise ValueError(f"incomplete score join: {split}, seed {seed}")
    except (KeyError, ValueError) as error:
        parser.error(str(error))
    with args.output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["split", "role", "label", "distance", "seed", "crops", "source_stills", "scenes",
                         "saved_accepted", "capped_accepted"])
        for (split, role, label, scope, seed), scores in sorted(groups.items()):
            stills = {identifier[:2] for identifier, _ in scores}
            scenes = {scene for scene, _ in stills}
            saved = sum(value >= seeds[seed]["saved_threshold"] for _, value in scores)
            capped = sum(value >= seeds[seed]["capped_threshold"] for _, value in scores)
            writer.writerow([split, role, label, scope, seed, len(scores), len(stills), len(scenes), saved, capped])
    print(f"Wrote {len(groups)} role, distance and seed groups to {args.output}.")


if __name__ == "__main__":
    main()
