"""Join fixed-camera frames to visibility proxies and review detector proposals."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from occlusion_fixtures import visibility

PPM_NAME = re.compile(r"f(\d{7})\.ppm\Z")


def timestamp(frame):
    match = PPM_NAME.fullmatch(frame.name)
    if match is None:
        raise ValueError(f"invalid figure-view timestamp: {frame.name}")
    return int(match[1]) / 1000


def nearest(times, target):
    i = bisect_left(times, target)
    candidates = range(max(0, i - 1), min(len(times), i + 1))
    return min(candidates, key=lambda j: abs(times[j] - target))


def geometry_rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        row["time_s"] = float(row["time_s"])
        row["body_cover"] = float(row["body_cover"]) if row["body_cover"] else None
    times = [row["time_s"] for row in rows]
    if not times or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError(f"empty or unordered geometry input: {path}")
    return rows, times


def contact_sheet(matched, output, fps):
    case_names = ("clear", "rail", "post", "absent")
    state_targets = [("post", "full-body-proxy"), ("post", "partial-body-proxy"),
                     ("rail", "partial-body-proxy"), ("post", "clear-body-proxy"),
                     ("post", "outside-horizontal")]
    selections = []
    for case, state in state_targets:
        eligible = [row for row in matched[case] if row["proxy"] == state]
        if not eligible:
            raise ValueError(f"capture has no samples for {case}: {state}")
        selections.append((case, state, eligible[len(eligible) // 2]["time_s"]))
    width, height = 300, 434
    sheet = Image.new("RGB", (width * len(case_names), height * len(selections)), "#1c2026")
    draw = ImageDraw.Draw(sheet)
    picked = []
    for row, (anchor_case, anchor_state, moment) in enumerate(selections):
        for col, case in enumerate(case_names):
            frames = matched[case]
            chosen = frames[nearest([item["time_s"] for item in frames], moment)]
            if abs(chosen["time_s"] - moment) > 1 / fps:
                raise ValueError(f"capture gap at {moment:.3f} s for {case}")
            with Image.open(chosen["path"]) as source:
                frame = source.convert("RGB")
            original_width = frame.width
            frame.thumbnail((width, height - 34))
            scale = frame.width / original_width
            outline = ImageDraw.Draw(frame)
            for x1, y1, x2, y2 in chosen["boxes"]:
                outline.rectangle((x1 * scale, y1 * scale, x2 * scale, y2 * scale), outline="#edcf77", width=2)
            x, y = col * width, row * height
            sheet.paste(frame, (x, y))
            draw.text((x + 4, y + height - 32), f"{case}  {chosen['time_s']:.3f}s  {chosen['proxy']}", fill="white")
            draw.text((x + 4, y + height - 17), f"proposals: {len(chosen['boxes'])}", fill="#edcf77")
            picked.append(dict(anchor=anchor_case, anchor_state=anchor_state, case=case, frame=chosen["frame"]))
    sheet.save(output / "matched_review.jpg", quality=91)
    return picked


def score(captures, output):
    capture = json.loads((captures / "capture.json").read_text(encoding="utf-8"))
    fixtures = Path(capture["fixtures"])
    manifest_bytes = (fixtures / "manifest.json").read_bytes()
    if hashlib.sha256(manifest_bytes).hexdigest() != capture["fixture_manifest_sha256"]:
        raise ValueError("fixture manifest changed after capture")
    manifest = json.loads(manifest_bytes)
    sources, geometries = {}, {}
    for name in manifest["cases"]:
        if capture["cases"].get(name, {}).get("exit") != 0:
            raise ValueError(f"capture incomplete for {name}")
        sources[name] = sorted((captures / name).glob("f*.ppm"))
        if len(sources[name]) != capture["cases"][name]["frames"]:
            raise ValueError(f"capture count changed for {name}")
        geometry_path = fixtures / (name + "_truth.csv")
        if hashlib.sha256(geometry_path.read_bytes()).hexdigest() != capture["geometry_sha256"][name]:
            raise ValueError(f"geometry changed after capture for {name}")
        geometries[name] = geometry_rows(geometry_path)
    output.mkdir()
    os.environ.setdefault("YOLO_OFFLINE", "True")
    import numpy as np
    from ultralytics import YOLO

    weights = ROOT / "sources/downloads/yolo/yolo11n.pt"
    model = YOLO(str(weights))
    summary = dict(detector_sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),
                   imgsz=1280, conf=0.25, classes=[0], cases={})
    matched = defaultdict(list)
    with (output / "frames.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["case", "frame", "time_s", "geometry_time_s", "proxy",
                         "body_cover", "torso_blocked", "proposal_count", "boxes_xyxy"])
        for name, source in sources.items():
            geometry, times = geometries[name]
            counts = defaultdict(Counter)
            # Pass RGB frames via arrays since loader support for PPM varies by version.
            for start in range(0, len(source), 12):
                batch = source[start:start + 12]
                images = []
                for frame in batch:
                    with Image.open(frame) as image:
                        if list(image.size) != manifest["camera"]["image"]:
                            raise ValueError(f"incorrect captured dimensions: {frame}")
                        images.append(np.ascontiguousarray(np.asarray(image.convert("RGB"))[:, :, ::-1]))
                detections = model.predict(images, imgsz=1280, conf=0.25, classes=[0], device=0, verbose=False)
                for frame, result in zip(batch, detections, strict=True):
                    t = timestamp(frame)
                    truth = geometry[nearest(times, t)]
                    if abs(truth["time_s"] - t) > 1 / manifest["sample_hz"]:
                        raise ValueError(f"frame has no nearby geometry: {frame}")
                    state = visibility(truth)
                    boxes = result.boxes.xyxy.cpu().tolist()
                    count = counts[state]
                    count["frames"] += 1
                    count["frames_with_any_proposal"] += bool(boxes)
                    count["person_proposals"] += len(boxes)
                    writer.writerow([name, frame.name, t, truth["time_s"], state, truth["body_cover"],
                                     truth["torso_blocked"], len(boxes), json.dumps(boxes)])
                    matched[name].append(dict(frame=frame.name, path=frame, time_s=t, proxy=state, boxes=boxes))
            summary["cases"][name] = dict(counts)
    summary["review_selections"] = contact_sheet(matched, output, capture["fps"])
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary["cases"], indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        score(args.captures, args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
