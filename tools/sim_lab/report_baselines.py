"""Summarize paired baseline runs with explicit frame counts and provenance checks."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import outcome, provenance_changes, read_json


def expected_course_change(change, normal, crossing):
    if change in ("scenario.case", "scenario.world"):
        return True
    if change == "assets.sim/gazebo/worlds/shirt_follow_mpfb_textured.sdf":
        return "sim/gazebo/worlds/shirt_follow_mpfb_textured.sdf" not in crossing["assets"]
    if change == "assets.sim/gazebo/worlds/shirt_course_cross.sdf":
        return "sim/gazebo/worlds/shirt_course_cross.sdf" not in normal["assets"]
    if change.startswith("assets.sim/gazebo/models/actor_mpfb_red/"):
        return change.removeprefix("assets.") not in crossing["assets"]
    return False


def summarize(directory):
    evidence = outcome(directory)
    score = evidence["score"]
    if not score:
        return {"capture": evidence["attempt"]["status"], "scored": False,
                "error": evidence["attempt"].get("error")}
    result = score[0]
    camera = result["camera_metrics"]
    legacy = read_json(directory / "result.json")
    state_seconds = {}
    if camera["first_tracking_s"] is not None:
        start, end = camera["first_tracking_s"], camera["active_end_s"]
        events = result["state_events"]
        for index, event in enumerate(events):
            next_time = events[index + 1]["control_s"] if index + 1 < len(events) else end
            elapsed = min(end, next_time) - max(start, event["control_s"])
            if elapsed > 0:
                state = event["state"]
                state_seconds[state] = state_seconds.get(state, 0.0) + elapsed
    return {"capture": evidence["attempt"]["status"], "scored": True, "outcome": result["outcome"],
            "legacy_first_to_last_tracking_s": result["duration_s"], "forward_band_pct": legacy.get("in_band_pct"),
            "horizontal_min_m": result["horizontal_min_m"], "overhead_proxy_min_m": result["body_over_head_proxy_min_m"],
            "camera_px": camera["camera"]["image"], "full_follow": camera["full_follow"],
            "seconds_12_to_18": camera["seconds_12_to_18"],
            "capture_interval_median_s": camera["capture_interval_median_s"],
            "receive_interval_median_s": camera["receive_interval_median_s"], "state_events": result["state_events"],
            "control_state_seconds": {key: round(value, 3) for key, value in state_seconds.items()},
            "issues": result["issues"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", type=Path, nargs="+")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    pairs = {}
    for series in args.series:
        for case_path in sorted(series.glob("*.json")):
            case = read_json(case_path)
            if case.get("case") not in ("normal", "crossing"):
                continue
            pair = pairs.setdefault(case["seed"], {})
            if case["case"] in pair:
                parser.error(f"duplicate planned case and seed: {case['case']} {case['seed']}")
            pair[case["case"]] = series / case_path.stem
    if not pairs:
        parser.error("no baseline case files")
    report, controls = [], {}
    for seed, pair in sorted(pairs.items()):
        expected = [pair.get(case) for case in ("normal", "crossing")]
        manifests = [path / "manifest.json" for path in expected if path is not None]
        changes = unexpected = None
        if len(manifests) == 2 and all(path.is_file() for path in manifests):
            normal, crossing = map(read_json, manifests)
            changes = provenance_changes(normal, crossing)
            unexpected = [value for value in changes if not expected_course_change(value, normal, crossing)]
        across_seeds = {}
        for case, path in pair.items():
            manifest_path = path / "manifest.json"
            if not manifest_path.is_file():
                continue
            manifest = read_json(manifest_path)
            control = controls.setdefault(case, manifest)
            drift = [value for value in provenance_changes(control, manifest) if value != "scenario.seed"]
            if drift:
                across_seeds[case] = drift
        report.append(dict(seed=seed, provenance_changes=changes, unexpected_changes=unexpected,
                           unexpected_changes_across_seeds=across_seeds,
                           cases={case: summarize(path) for case, path in pair.items()}))
    content = json.dumps(report, indent=2, allow_nan=False) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(content)
    else:
        print(content, end="")
    return int(any(row["unexpected_changes"] or row["unexpected_changes_across_seeds"] for row in report))


if __name__ == "__main__":
    sys.exit(main())
