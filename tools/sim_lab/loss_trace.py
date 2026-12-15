"""Summarize each saved follow interruption and its projected camera evidence."""
import argparse
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit"))
from camera_metrics import target_box, window


def read_vision(directory):
    files = list(directory.glob("run_*_vision.csv"))
    if len(files) != 1:
        raise ValueError(f"{directory}: expected one vision CSV, got {len(files)}")
    with files[0].open(newline="", encoding="utf-8-sig") as source:
        return [(float(row["rx_s"]), row) for row in csv.DictReader(source)]


def trace(directory):
    score = json.loads((directory / "score.json").read_text(encoding="utf-8"))[0]
    metrics = score["camera_metrics"]
    actor = metrics["actor"]
    shape = metrics["camera"]["image"]
    vision = read_vision(directory)
    events = score["state_events"]
    interruptions = []
    for index, event in enumerate(events):
        if event["state"] != "lost":
            continue
        start = event["control_s"]
        end_event = next((item for item in events[index + 1:] if item["state"] in ("tracking", "stopped")), None)
        end = end_event["control_s"] if end_event else metrics["active_end_s"]
        if end is None or end <= start:
            continue
        before = [row for time, row in vision if start - 1 <= time < start]
        during = [row for time, row in vision if start <= time < end]
        # Projected truth may be absent behind the camera or during stream gaps.
        absent_but_detector_active = sum(target_box(row["truth"], actor) is None and int(row["n_det"]) > 0
                                        for row in during)
        interruptions.append(dict(
            start_control_s=start, start_sim_s=event["sim_s"], end_control_s=end,
            duration_s=round(end - start, 3), next_state=end_event["state"] if end_event else None,
            prior_second=window(before, actor, *shape), during=window(during, actor, *shape),
            any_detection_during=sum(int(row["n_det"]) > 0 for row in during),
            absent_truth_with_any_detection=absent_but_detector_active,
        ))
    return dict(attempt=str(directory), outcome=score["outcome"], interruptions=interruptions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("attempts", type=Path, nargs="+")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    content = json.dumps([trace(path) for path in args.attempts], indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(content)
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
