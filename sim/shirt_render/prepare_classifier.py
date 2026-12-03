"""Turn the renders into classifier crops (and keep labelled frames for the later combined model).

    python prepare_classifier.py

Reads every train_data folder that has a meta.json; folders named test* are the test split. Writes classifier_data/{train,val,test}/{target,other},
classifier_data/index.csv, and for each part images/*.jpg plus labels/*.txt with the classes
0 person, 1 target. The raw PNG renders are removed once their JPG exists.
"""
import csv
import json
import random
import zlib
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

from data_paths import CROPS, SCENES
from effects import camera_effects, square

HERE = Path(__file__).resolve().parent
SOURCE, OUT = SCENES, CROPS
MIN_VISIBLE, MIN_HEIGHT = 0.45, 30
VAL_EVERY = 11                      # every 11th training scene is held out for validation


def one(job):
    part, number, item, width, height = job
    folder = SOURCE / part
    raw = folder / "raw" / f"{item['file']}.png"
    im = cv2.imread(str(raw))
    if im is None:
        return []
    rng = np.random.default_rng([zlib.crc32(part.encode()), number])
    im = camera_effects(im, rng)
    cv2.imwrite(str(folder / "images" / f"{item['file']}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 93])
    split = "test" if part.startswith("test") else "val" if number % VAL_EVERY == 0 else "train"
    rows, lines = [], []
    for k, p in enumerate(item["people"]):
        x0, y0, x1, y1 = p["box"]
        if p["visible"] >= 0.15:
            lines.append(f"{int(p['target'])} {(x0 + x1) / 2 / width:.6f} {(y0 + y1) / 2 / height:.6f} "
                         f"{(x1 - x0) / width:.6f} {(y1 - y0) / height:.6f}")
        if p["visible"] < MIN_VISIBLE or y1 - y0 < MIN_HEIGHT:
            continue
        w, h = x1 - x0, y1 - y0                      # jitter the box the way a detector would
        jx, jy = rng.uniform(-0.07, 0.07, 2) * w, rng.uniform(-0.05, 0.05, 2) * h
        crop = im[int(max(0, y0 + jy[0])):int(min(height, y1 + jy[1])), int(max(0, x0 + jx[0])):int(min(width, x1 + jx[1]))]
        if crop.size == 0:
            continue
        kind = "target" if p["target"] else "other"
        name = f"{part}_{item['file']}_{k}.jpg"
        rows.append((split, kind, name, p["person"], p["distance_m"], p["visible"], item["light"], crop.shape[0]))
        cv2.imwrite(str(OUT / split / kind / name), square(crop), [cv2.IMWRITE_JPEG_QUALITY, 95])
    (folder / "labels" / f"{item['file']}.txt").write_text("\n".join(lines))
    raw.unlink()
    return rows


def main():
    jobs = []
    for part in sorted(p.parent.name for p in SOURCE.glob("*/meta.json")):
        meta = json.loads((SOURCE / part / "meta.json").read_text())
        for sub in ("images", "labels"):
            (SOURCE / part / sub).mkdir(exist_ok=True)
        jobs += [(part, n, item, meta["width"], meta["height"]) for n, item in enumerate(meta["images"])]
    for split in ("train", "val", "test"):
        for kind in ("target", "other"):
            (OUT / split / kind).mkdir(parents=True, exist_ok=True)
    with Pool(12) as pool:
        rows = [row for found in pool.map(one, jobs, chunksize=8) for row in found]
    # even out the training classes by dropping surplus "other" crops
    random.seed(0)
    train_targets = sum(r[0] == "train" and r[1] == "target" for r in rows)
    others = [r for r in rows if r[0] == "train" and r[1] == "other"]
    hard = [r for r in others if r[3].startswith("blue")]
    easy = [r for r in others if not r[3].startswith("blue")]
    random.shuffle(easy)
    random.shuffle(hard)
    # as many "other" as target crops: about two thirds blue lookalikes, one third other colours
    keep = hard[:int(train_targets * 0.67)] + easy[:train_targets - int(train_targets * 0.67)]
    for r in set(others) - set(keep):
        (OUT / "train" / "other" / r[2]).unlink()
    kept = [r for r in rows if not (r[0] == "train" and r[1] == "other")] + keep
    with open(OUT / "index.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("split", "kind", "file", "person", "distance_m", "visible", "light", "height_px"))
        writer.writerows(kept)
    counts = {}
    for r in kept:
        counts[f"{r[0]}/{r[1]}"] = counts.get(f"{r[0]}/{r[1]}", 0) + 1
    print("scenes", len(jobs), json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
