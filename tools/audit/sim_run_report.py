"""Read saved follow attempts and report visibility and truth geometry independently."""
import argparse
import csv
import gzip
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from course_score import one as legacy_course_score
from camera_metrics import measure


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def read_attempt(directory, profile, actor="target_blue"):
    result_file = directory / "result.json"
    result = json.loads(result_file.read_text(encoding="utf-8")) if result_file.is_file() else {}
    report = dict(attempt=directory.name, outcome=result.get("end"), duration_s=result.get("lasted_s"),
                  legacy_forward_min_m=result.get("nearest_any_m"), legacy_course=None,
                  horizontal_min_m=None, body_over_head_proxy_min_m=None, geometry_samples=0,
                  missing_actor_samples=0, joined_active_rows=0, active_rows=0, state_events=[], issues=[])
    issues = report["issues"]
    manifest_file = directory / "manifest.json"
    camera = None
    if manifest_file.is_file():
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        scene = manifest["scenario"]
        actor = scene["actor"]
        camera = manifest.get("camera", profile["camera_as_built" if scene["camera"] == "asbuilt" else "camera"])
        report.update(vehicle=scene["vehicle"], actor=actor, camera_metrics=None)
    if not result:
        issues.append("missing result")
    vision_files = sorted(directory.glob("run_*_vision.csv"))
    if len(vision_files) != 1:
        issues.append("expected exactly one vision log")
        return report
    vision = vision_files[0]
    control = vision.with_name(vision.name.replace("_vision.csv", ".csv"))
    if not control.is_file():
        issues.append("missing control log")
        return report
    samples = rows(vision)
    by_frame = {r["seq"]: float(r["stamp_s"]) for r in samples}
    if len(by_frame) != len(samples):
        issues.append("duplicate vision frame IDs")
        return report
    stamps = [float(r["stamp_s"]) for r in samples]
    if any(b < a for a, b in zip(stamps, stamps[1:])):
        issues.append("vision capture clock moved backwards")
        return report
    controls = rows(control)
    if camera is not None:
        report["camera_metrics"] = measure(samples, controls, actor, camera)
    previous = None
    for row in controls:
        state = row["state"]
        if state != previous:
            report["state_events"].append(dict(state=state, control_s=float(row["t_s"]),
                                               frame_id=row["frame_id"], sim_s=by_frame.get(row["frame_id"])))
            previous = state
    active = [r for r in controls if r["state"] != "idle"]
    joined = [by_frame[r["frame_id"]] for r in active if r["frame_id"] in by_frame]
    report.update(active_rows=len(active), joined_active_rows=len(joined))
    if len(joined) != len(active):
        issues.append("active control rows missing vision timestamps")
    # Compatibility metrics retain the original scorer's assumptions and names.
    if "lasted_s" in result and "end" in result:
        report["legacy_course"] = legacy_course_score(directory)
    truth_file = directory / "flight.json.gz"
    if not truth_file.is_file():
        issues.append("missing simulator truth")
        return report
    if not joined:
        issues.append("no joined active interval")
        return report
    if any(b < a for a, b in zip(joined, joined[1:])):
        issues.append("joined control clock moved backwards")
        return report
    with gzip.open(truth_file, "rt", encoding="utf-8") as stream:
        truth = json.load(stream)["frames"]
    head = float(manifest.get("target_height_m", profile["target"]["sim_figure_height_m"])
                 if manifest_file.is_file() else profile["target"]["sim_figure_height_m"])
    horizontal, overhead = [], []
    for frame in truth:
        if not joined[0] <= frame["sim_s"] <= joined[-1] + 1:
            continue
        person = frame["figures"].get(actor)
        if person is None:
            report["missing_actor_samples"] += 1
            continue
        drone = frame["drone"]
        distance = math.hypot(drone[0] - person[0], drone[1] - person[1])
        horizontal.append(distance)
        if distance < 0.7:
            overhead.append(drone[2] - head)
    report.update(horizontal_min_m=min(horizontal, default=None),
                  body_over_head_proxy_min_m=min(overhead, default=None), geometry_samples=len(horizontal))
    if not horizontal:
        issues.append("no truth samples for actor in active interval")
    if report["missing_actor_samples"]:
        issues.append("actor missing in some truth samples")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--profile", type=Path, default=Path("sim/flight_profile.json"))
    parser.add_argument("--actor", default="target_blue")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    attempts = []
    for directory in args.directories:
        if not directory.is_dir():
            parser.error(f"missing directory: {directory}")
        children = sorted(p for p in directory.glob("place_*") if p.is_dir())
        attempts.extend(dict(source=str(item), **read_attempt(item, profile, args.actor))
                        for item in children or [directory])
    output = json.dumps(attempts, indent=2, allow_nan=False)
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(output + "\n")
    else:
        print(output)


if __name__ == "__main__":
    main()
