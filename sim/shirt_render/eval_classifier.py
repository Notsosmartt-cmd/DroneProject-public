"""Score the trained shirt classifier and a plain colour check on the same held-out crops.

    python eval_classifier.py runs/shirt_cls/weights/best.pt ../../sources/downloads/yolo/yolo11n.pt \
        ../../sources/downloads/boohoo-bmm99297

Also runs a very small check on real photographs: the retailer's model photos (wearing the shirt)
against people in the two sample pictures shipped with Ultralytics (not wearing it).
"""
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np
import ultralytics
from ultralytics import YOLO

from data_paths import CROPS, MODEL
from effects import square

HERE = Path(__file__).resolve().parent
DATA = CROPS


def colour_score(path_or_image):
    """Share of the torso area that is the shirt's kind of blue."""
    im = cv2.imread(str(path_or_image)) if isinstance(path_or_image, (str, Path)) else path_or_image
    keep = np.any(np.abs(im.astype(int) - 114) > 6, axis=2)
    cols, rows = np.flatnonzero(keep.mean(0) > 0.5), np.flatnonzero(keep.mean(1) > 0.2)
    if len(cols) and len(rows):                       # remove the grey padding
        im = im[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    h, w = im.shape[:2]
    torso = cv2.cvtColor(im[int(h * 0.18):int(h * 0.52), int(w * 0.25):int(w * 0.75)], cv2.COLOR_BGR2HSV)
    if torso.size == 0:
        return 0.0
    hue, sat, val = torso[..., 0] * 2.0, torso[..., 1] / 2.55, torso[..., 2] / 2.55
    return float(((hue > 208) & (hue < 236) & (sat > 45) & (val > 10)).mean())


def classifier_scores(model, images):
    scores = []
    for start in range(0, len(images), 256):
        for out in model.predict(images[start:start + 256], imgsz=128, device=0, verbose=False):
            index = {n: i for i, n in out.names.items()}["target"]
            scores.append(float(out.probs.data[index]))
    return np.array(scores)


def best_threshold(scores, truth):
    grid = np.linspace(0.01, 0.99, 99)
    return float(max(grid, key=lambda t: (scores[truth] >= t).mean() + (scores[~truth] < t).mean()))


def table(rows, scores, threshold):
    truth = np.array([r["kind"] == "target" for r in rows])
    said = scores >= threshold
    out = {"target_found": round(float(said[truth].mean()), 3), "others_wrongly_accepted": round(float(said[~truth].mean()), 3),
           "balanced_accuracy": round(float((said[truth].mean() + 1 - said[~truth].mean()) / 2), 3),
           "targets": int(truth.sum()), "others": int((~truth).sum())}
    groups = {
        "lookalike plain blue long sleeve accepted": lambda r: r["person"].startswith("blue_long"),
        "same cloth and shade, no print, accepted": lambda r: r["person"] == "blue_long_exact",
        "blue short sleeve accepted": lambda r: r["person"] == "blue_short",
        "navy accepted": lambda r: r["person"] == "navy_long",
        "other colours accepted": lambda r: r["kind"] == "other" and not r["person"].startswith(("blue", "navy")),
        "target found under 6 m": lambda r: r["kind"] == "target" and float(r["distance_m"]) < 6,
        "target found 6-10 m": lambda r: r["kind"] == "target" and 6 <= float(r["distance_m"]) < 10,
        "target found 10 m and over": lambda r: r["kind"] == "target" and float(r["distance_m"]) >= 10,
    }
    for name, pick in groups.items():
        mask = np.array([pick(r) for r in rows])
        if mask.any():
            out[name] = [round(float(said[mask].mean()), 3), int(mask.sum())]
    return out


def main():
    classifier, detector = YOLO(sys.argv[1]), YOLO(str(Path(sys.argv[2]).resolve()))
    reference = Path(sys.argv[3]).resolve()
    index = list(csv.DictReader(open(DATA / "index.csv")))
    tag = sys.argv[4] if len(sys.argv) > 4 else ""     # e.g. "_first_model"
    MODEL.mkdir(parents=True, exist_ok=True)
    result = {}
    splits = {s: [r for r in index if r["split"] == s] for s in ("val", "test")}
    paths = {s: [str(DATA / s / r["kind"] / r["file"]) for r in rows] for s, rows in splits.items()}
    methods = {"classifier": lambda p: classifier_scores(classifier, p),
               "colour check": lambda p: np.array([colour_score(x) for x in p])}

    # real photographs: crop every person the stock detector finds
    real, truth = [], []
    others = Path(ultralytics.__file__).parent / "assets"
    for photo, wears in [(p, True) for p in sorted(reference.glob("*.jpg"))] + [(p, False) for p in sorted(others.glob("*.jpg"))]:
        im = cv2.imread(str(photo))
        boxes = detector.predict(im, imgsz=640, conf=0.4, classes=[0], device=0, verbose=False)[0].boxes.xyxy.cpu().numpy()
        for x0, y0, x1, y1 in boxes.astype(int):
            if y1 - y0 >= 60:
                real.append(square(im[y0:y1, x0:x1]))
                truth.append(wears)
    truth = np.array(truth)

    for name, score in methods.items():
        val_scores = score(paths["val"])
        threshold = best_threshold(val_scores, np.array([r["kind"] == "target" for r in splits["val"]]))
        entry = {"threshold": round(threshold, 2), "rendered_test": table(splits["test"], score(paths["test"]), threshold)}
        real_scores = score(real)
        entry["real_photos"] = {"wearing_shirt_accepted": f"{int((real_scores[truth] >= threshold).sum())} of {int(truth.sum())}",
                                "not_wearing_it_accepted": f"{int((real_scores[~truth] >= threshold).sum())} of {int((~truth).sum())}",
                                "scores_wearing": [round(float(x), 2) for x in real_scores[truth]],
                                "scores_not": [round(float(x), 2) for x in real_scores[~truth]]}
        result[name] = entry
    (MODEL / f"shirt_eval{tag}.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    tiles = [cv2.resize(x, (200, 200)) for x in real]
    if tiles:
        scores = classifier_scores(classifier, real)
        for tile, s, t in zip(tiles, scores, truth):
            cv2.rectangle(tile, (0, 0), (199, 24), (0, 0, 0), -1)
            cv2.putText(tile, f"{'worn' if t else 'not'}  score {s:.2f}", (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        while len(tiles) % 5:
            tiles.append(np.zeros((200, 200, 3), np.uint8))
        cv2.imwrite(str(MODEL / f"real_photo_check{tag}.jpg"), np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]))


if __name__ == "__main__":
    main()
