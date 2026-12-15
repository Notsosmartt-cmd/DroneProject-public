"""Trace moving-camera lock associations with explicit uncertainty and clock gaps."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "audit")]
from gazebo_lock_review import active_window, iou, tracks_full, truth_full
from scenario import sha256

FIELDS = ("run", "seq", "control_s", "capture_s", "end_s", "status", "locked_id", "candidate",
          "best_iou", "second_iou", "target_visible", "target_covered", "visible_people",
          "target_competing_iou", "event")


def association(lock, tracks, truth, minimum, margin):
    if lock < 0:
        return "no-lock", "", None, None
    if lock not in tracks or not tracks[lock]["seen"]:
        return "unobserved-lock", "", None, None
    if not truth:
        return "missing-truth", "", None, None
    scores = sorted((iou(tracks[lock]["box"], record["box"]), name)
                    for name, record in truth.items() if record["visible"])
    best, actor = scores[-1] if scores else (0.0, "")
    second = scores[-2][0] if len(scores) > 1 else 0.0
    if best < minimum:
        return "unmatched", actor, best, second
    if second >= minimum and best - second <= margin:
        return "ambiguous", actor, best, second
    return "target" if actor == "target_blue" else "other", actor, best, second


def trace(path, minimum, margin, max_gap):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError(f"empty vision file: {path}")
    times = [float(row["t_s"]) for row in rows]
    sequences = [int(row["seq"]) for row in rows]
    if any(a >= b for a, b in zip(times, times[1:])) or any(a >= b for a, b in zip(sequences, sequences[1:])):
        raise ValueError(f"duplicate or backwards clock or frame sequence: {path}")
    for row, start, end in zip(rows, times, times[1:] + times[-1:], strict=True):
        lock = int(row["locked_id"])
        truth = truth_full(row["truth"])
        target = truth.get("target_blue", {})
        visible = [name for name, record in truth.items() if record["visible"]]
        competing_iou = (max((iou(target["box"], truth[name]["box"]) for name in visible if name != "target_blue"),
                             default=0.0) if target.get("visible") else None)
        status, actor, best, second = association(lock, tracks_full(row["tracks"]), truth, minimum, margin)
        if end - start > max_gap:
            status = "clock-gap"
        yield dict(zip(FIELDS, (path.name, int(row["seq"]), start, float(row["stamp_s"]), end, status,
                               lock, actor, best, second, target.get("visible"), target.get("covered"),
                               "|".join(sorted(visible)), competing_iou, row["event"]), strict=True))


def summarize(rows, window):
    totals, spans = Counter(), []
    for row in rows:
        start, end = row["control_s"], row["end_s"]
        if window is not None:
            start, end = max(start, window[0]), min(end, window[1])
        if end <= start:
            continue
        status = row["status"]
        actor = row["candidate"] if status == "other" else ""
        totals[status] += end - start
        if spans and (status, actor, start) == (spans[-1]["status"], spans[-1]["actor"], spans[-1]["end_s"]):
            spans[-1]["end_s"] = end
        else:
            spans.append(dict(status=status, actor=actor, start_s=start, end_s=end))
    for span in spans:
        span["seconds"] = round(span["end_s"] - span["start_s"], 6)
    return dict(seconds={key: round(value, 6) for key, value in sorted(totals.items())}, spans=spans)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--margin", type=float, default=0.10)
    parser.add_argument("--minimum-iou", type=float, default=0.30)
    parser.add_argument("--max-gap", type=float, default=0.5)
    args = parser.parse_args()
    paths = sorted(args.source.glob("run_*_vision.csv"))
    if not paths:
        parser.error("no vision files in source folder")
    if not (0 < args.minimum_iou <= 1 and 0 <= args.margin <= 1 and 0 < args.max_gap < float("inf")):
        parser.error("invalid IoU threshold, margin or gap")
    report = dict(source=str(args.source), minimum_iou=args.minimum_iou, margin=args.margin,
                  max_gap_s=args.max_gap, scorer_sha256=sha256(Path(__file__)), runs=[])
    try:
        all_rows = []
        for path in paths:
            control = path.with_name(path.name.removesuffix("_vision.csv") + ".csv")
            if not control.is_file():
                raise ValueError(f"missing control log: {control}")
            rows = list(trace(path, args.minimum_iou, args.margin, args.max_gap))
            window = active_window(str(path))
            report["runs"].append(dict(run=path.name, frames=len(rows), vision_sha256=sha256(path),
                                       control_sha256=sha256(control), active_window=window,
                                       full=summarize(rows, None),
                                       active=summarize(rows, window) if window else None))
            all_rows.extend(rows)
        args.output.mkdir()
        with (args.output / "frames.csv").open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(all_rows)
        (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Scored {len(paths)} recorded attempts into {args.output}.")


if __name__ == "__main__":
    main()
