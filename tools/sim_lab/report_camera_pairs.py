"""Compare landscape and portrait course runs with strict camera-only provenance."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import provenance_changes, read_json
from report_baselines import summarize


def compare_inputs(landscape, portrait):
    if landscape["scenario"]["camera"] != "profile" or portrait["scenario"]["camera"] != "asbuilt":
        raise ValueError("comparison requires a profile control and an asbuilt candidate")
    if not landscape.get("camera") or not portrait.get("camera"):
        raise ValueError("camera snapshots are required")
    if landscape["camera"]["image"] != [1280, 960] or portrait["camera"]["image"] != [960, 1280]:
        raise ValueError("camera snapshots do not match the landscape and as-built sizes")
    left_prefix = "sim/gazebo/camera_models/mono_cam/"
    right_prefix = "sim/gazebo/camera_models_asbuilt/mono_cam/"
    if left_prefix + "model.sdf" not in landscape["assets"] or right_prefix + "model.sdf" not in portrait["assets"]:
        raise ValueError("a camera model SDF is missing from the captured inputs")
    allowed = {"scenario.camera", "camera"}
    for file in ("model.sdf", "model.config"):
        left, right = left_prefix + file, right_prefix + file
        if left not in portrait["assets"]:
            allowed.add("assets." + left)
        if right not in landscape["assets"]:
            allowed.add("assets." + right)
    changes = provenance_changes(landscape, portrait)
    return changes, sorted(set(changes) - allowed)


def cases(series):
    indexed = {}
    for directory in series:
        for path in sorted(directory.glob("*.json")):
            case = read_json(path)
            if not isinstance(case, dict) or case.get("case") not in ("normal", "crossing"):
                continue
            key = case["seed"], case["case"]
            if key in indexed:
                raise ValueError(f"duplicate planned case: {key}")
            indexed[key] = directory / path.stem
    if not indexed:
        raise ValueError("no planned cases were found")
    return indexed


def summarize_capture(path):
    evidence = summarize(path)
    if evidence["scored"]:
        record = read_json(path / "score.json")[0]
        evidence["first_tracking_s"] = record["camera_metrics"]["first_tracking_s"]
    return evidence


def incomplete_pairs(pairs, seeds):
    expected = {(seed, case) for seed in seeds for case in ("normal", "crossing")}
    observed = {(row["seed"], row["case"]) for row in pairs}
    incomplete = {
        (row["seed"], row["case"])
        for row in pairs
        if row["unexpected"] is None or any(
            not side or side["capture"] != "captured" or not side["scored"]
            for side in (row["landscape"], row["portrait"])
        )
    }
    return sorted((expected ^ observed) | incomplete)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--landscape", type=Path, nargs="+", required=True)
    parser.add_argument("--portrait", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--require-seeds", type=int, nargs="+",
                        help="require both captured and scored courses for exactly these seeds")
    args = parser.parse_args()
    try:
        landscape = cases(args.landscape)
        portrait = cases(args.portrait)
        pairs = []
        for seed, case in sorted(set(landscape) | set(portrait)):
            key = seed, case
            row = dict(seed=seed, case=case, changes=None, unexpected=None)
            for side, lookup in (("landscape", landscape), ("portrait", portrait)):
                directory = lookup.get(key)
                row[side] = summarize_capture(directory) if directory is not None else None
            if key in landscape and key in portrait:
                left, right = [path / "manifest.json" for path in (landscape[key], portrait[key])]
                if left.is_file() and right.is_file():
                    row["changes"], row["unexpected"] = compare_inputs(read_json(left), read_json(right))
            pairs.append(row)
        result = json.dumps(pairs, indent=2, allow_nan=False) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(result)
        else:
            print(result, end="")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.require_seeds:
        incomplete = incomplete_pairs(pairs, args.require_seeds)
        if incomplete:
            print(f"Missing, incomplete or unplanned camera pairs: {incomplete}", file=sys.stderr)
            return 1
    return int(any(row["unexpected"] for row in pairs))


if __name__ == "__main__":
    sys.exit(main())
