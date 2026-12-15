"""Generate padded person proposals and a review sheet from saved Gazebo frames."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import sys

import cv2
from PIL import Image, ImageDraw

os.environ.setdefault("YOLO_OFFLINE", "True")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sim/shirt_render"))
from effects import square


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = sorted(args.frames.glob("f*.jpg"))
    if not source:
        parser.error("no saved frames found")
    out = args.output
    out.mkdir()
    (out / "proposals").mkdir()
    from ultralytics import YOLO

    weights = ROOT / "sources/downloads/yolo/yolo11n.pt"
    model = YOLO(str(weights))
    (out / "source.txt").write_text(
        f"{args.frames.resolve()}\n{weights}\nSHA-256 {hashlib.sha256(weights.read_bytes()).hexdigest()}\n",
        encoding="utf-8")
    proposals = []
    frame_counts = []
    for result in model.predict([str(p) for p in source], imgsz=1280, conf=0.25,
                                classes=[0], device=0, stream=True, verbose=False):
        frame = Path(result.path)
        boxes = sorted(result.boxes.xyxy.cpu().tolist(), key=lambda box: box[0])
        frame_counts.append((frame.name, len(boxes)))
        height, width = result.orig_img.shape[:2]
        digest = hashlib.sha256(frame.read_bytes()).hexdigest()
        for index, box in enumerate(boxes, 1):
            x1, y1, x2, y2 = [round(v) for v in box]
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(width, x2), min(height, y2)
            if x1 >= x2 or y1 >= y2:
                continue
            key = f"{frame.stem}_{index}"
            crop = out / "proposals" / (key + ".jpg")
            if not cv2.imwrite(str(crop), square(result.orig_img[y1:y2, x1:x2])):
                raise OSError(f"could not write {crop}")
            proposals.append((key, frame.name, x1, y1, x2, y2, digest,
                              hashlib.sha256(crop.read_bytes()).hexdigest()))
    with (out / "proposals.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "frame", "x1", "y1", "x2", "y2", "frame_sha256", "sha256"])
        writer.writerows(proposals)
    with (out / "frames.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["frame", "detector_boxes"])
        writer.writerows(frame_counts)
    if proposals:
        sheet = Image.new("RGB", (1000, ((len(proposals) + 7) // 8) * 140), "#222222")
        draw = ImageDraw.Draw(sheet)
        for pos, (key, *_) in enumerate(proposals, 1):
            x, y = ((pos - 1) % 8) * 125, ((pos - 1) // 8) * 140
            with Image.open(out / "proposals" / (key + ".jpg")) as im:
                im.thumbnail((120, 113))
                sheet.paste(im, (x, y))
            draw.text((x, y + 115), f"{pos}: {key}", fill="white")
        sheet.save(out / "review.jpg", quality=93)
    print(len(frame_counts), "frames;", len(proposals), "proposals")


if __name__ == "__main__":
    main()
