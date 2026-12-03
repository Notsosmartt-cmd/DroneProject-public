"""Add camera effects to the renders, write detector labels and cut the person crops.

    python make_dataset.py

Reads dataset/raw and dataset/meta.json (from walk_scene.py). Writes
dataset/images, dataset/labels (YOLO format, one class: person),
dataset/crops/{target,other}, dataset/sequence.mp4 and dataset/overview.jpg.
"""
import json
import shutil
from pathlib import Path

import cv2
import numpy as np

DATA = Path(__file__).resolve().parent / "dataset"
MIN_VISIBLE, MIN_HEIGHT = 0.45, 30          # smaller or more hidden people get no crop

meta = json.loads((DATA / "meta.json").read_text())
W, H = meta["width"], meta["height"]
for sub in ("images", "labels", "crops"):
    shutil.rmtree(DATA / sub, ignore_errors=True)
for sub in ("images", "labels", "crops/target", "crops/other"):
    (DATA / sub).mkdir(parents=True)


def camera_effects(im, rng):
    """Blur, exposure, colour cast, noise and compression, roughly like a small moving camera."""
    length = int(rng.integers(1, 6))
    if length > 1:
        kernel = np.zeros((length, length), np.float32)
        kernel[length // 2, :] = 1.0 / length
        turn = cv2.getRotationMatrix2D((length / 2 - 0.5, length / 2 - 0.5), float(rng.uniform(0, 180)), 1.0)
        kernel = cv2.warpAffine(kernel, turn, (length, length))
        im = cv2.filter2D(im, -1, kernel / max(kernel.sum(), 1e-6))
    im = cv2.GaussianBlur(im, (0, 0), float(rng.uniform(0.3, 0.9)))
    gain = rng.uniform(0.8, 1.2) * np.array([rng.uniform(0.92, 1.08), 1.0, rng.uniform(0.92, 1.08)])
    out = im.astype(np.float32) * gain
    out += rng.normal(0, rng.uniform(1.0, 6.0), out.shape)
    out = np.clip(out, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(55, 95))])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


counts = {"target": 0, "other": 0}
by_person, tiles, sequence = {}, {"target": [], "other": []}, []
for n, item in enumerate(meta["images"]):
    rng = np.random.default_rng(1000 + n)
    raw = cv2.imread(str(DATA / "raw" / f"{item['file']}.png"))
    if item["kind"] == "sequence":
        rng = np.random.default_rng(7)               # one steady camera look for the video
    im = camera_effects(raw, rng)
    cv2.imwrite(str(DATA / "images" / f"{item['file']}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    lines = []
    for k, p in enumerate(item["people"]):
        x0, y0, x1, y1 = p["box"]
        if p["visible"] < 0.15:
            continue
        lines.append(f"0 {(x0 + x1) / 2 / W:.6f} {(y0 + y1) / 2 / H:.6f} {(x1 - x0) / W:.6f} {(y1 - y0) / H:.6f}")
        if item["kind"] == "still" and p["visible"] >= MIN_VISIBLE and y1 - y0 >= MIN_HEIGHT:
            # jitter the box the way a real detector would
            w, h = x1 - x0, y1 - y0
            jx, jy = rng.uniform(-0.06, 0.06, 2) * w, rng.uniform(-0.04, 0.04, 2) * h
            a, b = int(max(0, x0 + jx[0])), int(max(0, y0 + jy[0]))
            c, d = int(min(W, x1 + jx[1])), int(min(H, y1 + jy[1]))
            kind = "target" if p["target"] else "other"
            crop = im[b:d, a:c]
            cv2.imwrite(str(DATA / "crops" / kind / f"{item['file']}_{k}_{p['person']}.jpg"), crop)
            counts[kind] += 1
            by_person[p["person"]] = by_person.get(p["person"], 0) + 1
            tiles[kind].append(crop)
    (DATA / "labels" / f"{item['file']}.txt").write_text("\n".join(lines))
    if item["kind"] == "sequence":
        frame = im.copy()
        for p in item["people"]:
            if p["visible"] < 0.15:
                continue
            x0, y0, x1, y1 = (int(v) for v in p["box"])
            colour = (0, 220, 255) if p["target"] else (60, 60, 255)
            cv2.rectangle(frame, (x0, y0), (x1, y1), colour, 2)
            cv2.putText(frame, f"{'TARGET' if p['target'] else 'other'}  {int(p['visible'] * 100)}%", (x0, max(14, y0 - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, colour, 1, cv2.LINE_AA)
        cv2.putText(frame, "labels from the renderer, not a detector", (16, H - 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        sequence.append(frame)

if sequence:
    video = cv2.VideoWriter(str(DATA / "sequence.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), meta["fps"], (W, H))
    for frame in sequence:
        video.write(frame)
    video.release()
    picks = [sequence[int(i)] for i in np.linspace(0, len(sequence) - 1, 6)]
    rows = [np.hstack([cv2.resize(f, (640, 360)) for f in picks[i:i + 2]]) for i in (0, 2, 4)]
    cv2.imwrite(str(DATA / "sequence_frames.jpg"), np.vstack(rows))

stills = [m for m in meta["images"] if m["kind"] == "still"]
grid = []
for item in stills[:6]:
    frame = cv2.imread(str(DATA / "images" / f"{item['file']}.jpg"))
    for p in item["people"]:
        x0, y0, x1, y1 = (int(v) for v in p["box"])
        cv2.rectangle(frame, (x0, y0), (x1, y1), (0, 220, 255) if p["target"] else (60, 60, 255), 2)
    grid.append(cv2.resize(frame, (640, 360)))
top = np.vstack([np.hstack(grid[i:i + 2]) for i in (0, 2, 4)])


def strip(crops, title):
    cells = []
    for crop in crops[:: max(1, len(crops) // 12)][:12]:
        scale = min(100 / crop.shape[1], 190 / crop.shape[0])
        small = cv2.resize(crop, (max(1, int(crop.shape[1] * scale)), max(1, int(crop.shape[0] * scale))))
        cell = np.zeros((200, 106, 3), np.uint8)
        cell[5:5 + small.shape[0], 3:3 + small.shape[1]] = small
        cells.append(cell)
    row = np.hstack(cells + [np.zeros((200, 106, 3), np.uint8)] * (12 - len(cells)))
    bar = np.zeros((34, row.shape[1], 3), np.uint8)
    cv2.putText(bar, title, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1, cv2.LINE_AA)
    strip_image = np.vstack([bar, row])
    return cv2.resize(strip_image, (top.shape[1], int(strip_image.shape[0] * top.shape[1] / strip_image.shape[1])))


cv2.imwrite(str(DATA / "overview.jpg"), np.vstack([top, strip(tiles["target"], "crops: target"), strip(tiles["other"], "crops: other")]))
labelled = sum(len((DATA / "labels" / f"{m['file']}.txt").read_text().split("\n")) for m in meta["images"])
summary = {"images": len(meta["images"]), "stills": len(stills), "person_boxes": labelled, "crops": counts,
           "crops_by_person": by_person, "median_render_seconds": float(np.median([m["seconds"] for m in meta["images"]]))}
(DATA / "summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps(summary))
