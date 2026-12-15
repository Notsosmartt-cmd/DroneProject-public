"""Compare saved landscape-render framing with a geometry-only portrait reframe."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from camera_metrics import target_box

EDGE_MARGIN_PX = 3


def edge_flags(box, width, height):
    x1, y1, x2, y2 = box
    return (x1 <= EDGE_MARGIN_PX or x2 >= width - EDGE_MARGIN_PX,
            y1 <= EDGE_MARGIN_PX or y2 >= height - EDGE_MARGIN_PX)


def synthetic(batch):
    counts = defaultdict(Counter)
    for meta_path in sorted((batch / "frames").glob("*/meta.json")):
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        width, height = meta["width"], meta["height"]
        if width <= height:
            raise ValueError(f"expected a landscape source: {meta_path}")
        left = (width - height) / 2
        right = (width + height) / 2
        for image in meta["images"]:
            split = image["split"]
            targets = [person for person in image["people"] if person["target"]]
            stats = counts[split, "all"]
            stats["stills"] += 1
            stats["planned_cutoff"] += image.get("cutoff") is not None
            stats["target_expected"] += image["has_target"]
            stats["target_expected_without_projected_box"] += image["has_target"] and not targets
            for target in targets:
                box = target["box_full"]
                flags = edge_flags(box, width, height)
                portrait_side = box[0] <= left + EDGE_MARGIN_PX or box[2] >= right - EDGE_MARGIN_PX
                outside = box[2] <= left or box[0] >= right
                bands = ("all", "under_4m") if float(target["distance_m"]) < 4 else ("all", "4m_and_over")
                for band in bands:
                    group = counts[split, band]
                    group["projected_targets"] += 1
                    group["target_still_with_planned_cutoff"] += image.get("cutoff") is not None
                    group["landscape_side_edge"] += flags[0]
                    group["landscape_vertical_edge"] += flags[1]
                    group["portrait_side_edge_or_outside"] += portrait_side
                    group["portrait_entirely_outside_horizontal"] += outside
                    group["portrait_new_side_edge_or_outside"] += portrait_side and not flags[0]
                    group["portrait_vertical_unknown"] += flags[1]
    if not counts:
        raise ValueError(f"no render metadata: {batch}")
    return [dict(split=split, band=band, **count) for (split, band), count in sorted(counts.items())]


def simulated(directory):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    camera = manifest["camera"]
    scene = manifest["scenario"]
    score = json.loads((directory / "score.json").read_text(encoding="utf-8"))[0]
    metrics = score["camera_metrics"]
    start, end = metrics["first_tracking_s"], metrics["active_end_s"]
    width, height = camera["image"]
    vision, = directory.glob("run_*_vision.csv")
    values = Counter()
    if start is None:
        return dict(seed=scene["seed"], camera=scene["camera"], course=scene["case"], outcome=score["outcome"],
                    frames=0, projected=0, visible=0, visible_side_edge=0, visible_vertical_edge=0)
    with vision.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            if not start <= float(row["rx_s"]) <= end:
                continue
            values["frames"] += 1
            result = target_box(row["truth"], scene["actor"])
            if result is None:
                continue
            values["projected"] += 1
            visible, *box = result
            if visible:
                flags = edge_flags(box, width, height)
                values["visible"] += 1
                values["visible_side_edge"] += flags[0]
                values["visible_vertical_edge"] += flags[1]
    denominator = metrics["full_follow"]
    if (values["frames"], values["projected"], values["visible"]) != (
            denominator["frames"], denominator["frames_with_truth"], denominator["visible"]):
        raise ValueError(f"camera score denominator did not reproduce: {directory}")
    return dict(seed=scene["seed"], camera=scene["camera"], course=scene["case"], outcome=score["outcome"],
                **{key: values[key] for key in ("frames", "projected", "visible", "visible_side_edge", "visible_vertical_edge")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batches", type=Path, nargs="+", required=True)
    parser.add_argument("--series", type=Path, nargs="+", required=True)
    parser.add_argument("--seeds", type=int, nargs="+", help="restrict simulator inputs to these recorded seeds")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    runs = []
    for series in args.series:
        for score in sorted(series.glob("*/score.json")):
            run = simulated(score.parent)
            if args.seeds is None or run["seed"] in args.seeds:
                runs.append(run)
    report = dict(
        synthetic={str(batch): synthetic(batch) for batch in args.batches},
        simulator=runs,
        notes=("Synthetic box_full is clipped to the original frame. The centered portrait model swaps raster dimensions "
               "at constant pixel focal length, optical axis and pose. It does not predict recovered vertical pixels. "
               "Simulator edge counts use visible projected truth in the active window, not independently labelled image pixels."),
    )
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
