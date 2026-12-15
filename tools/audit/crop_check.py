"""Problem D5: does the node cut the classifier's crop as training does? Compares, for real detector boxes on rendered
stills, the node's crop (node/src/crop_check.cpp, ShirtClassifier::cut) with the training side's: the box cut as
prepare_v3.py cuts it (int() of the box, numpy slicing), padded by effects.square, then scaled to the input.

    python -I tools/audit/crop_check.py OUT.txt [--n 100] [--size 128]

Run from Windows; calls the node's tool in WSL (~/build/shirt_node_chain/crop_check). Boxes: the stock detector on
version 3.2 batch a's test stills (first n people). Reported: the mean and largest absolute difference per crop in
levels of 255, against the training square scaled with area averaging (OpenCV INTER_AREA, the node's) and with the
classifier's own loader (bilinear, ultralytics classify), and whether the person sits in the same place (the padding).
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
from effects import square  # noqa: E402

a = sys.argv[1:]
out_txt = Path(a[0])
n = int(a[a.index("--n") + 1]) if "--n" in a else 100
size = int(a[a.index("--size") + 1]) if "--size" in a else 128
from ultralytics import YOLO  # noqa: E402
det = YOLO(str(REPO / "sources" / "downloads" / "yolo" / "yolo11n.pt"))
frames = REPO / "sim" / "shirt_render" / "synthetic_data" / "v3.2_2026-12-08_camera_grid" / "batches" / "a" / "frames"
pairs = []
for meta in sorted(frames.glob("*/meta.json")):
    m = json.loads(meta.read_text())
    for im in m["images"]:
        if im["split"] != "test":
            continue
        path = meta.parent / f"{im['file']}.png"
        r = det.predict(str(path), imgsz=1280, conf=0.25, classes=[0], verbose=False)[0]
        for b in r.boxes.xyxy.cpu().numpy():
            if (b[3] - b[1]) >= 16:
                pairs.append((path, [float(v) for v in b]))
        if len(pairs) >= n:
            break
    if len(pairs) >= n:
        break
pairs = pairs[:n]
rows, tmp = [], Path(tempfile.mkdtemp(prefix="cropcheck_"))
by_image = {}
for k, (path, b) in enumerate(pairs):
    by_image.setdefault(path, []).append((k, b))
for path, items in by_image.items():
    d = tmp / f"img{len(rows)}"
    d.mkdir()
    wsl_img = "/mnt/" + str(path).replace(":", "").replace("\\", "/")[0].lower() + str(path).replace("\\", "/")[2:]
    wsl_out = "/mnt/" + str(d).replace("\\", "/")[0].lower() + str(d).replace("\\", "/")[2:]
    args = ["wsl", "-d", "Ubuntu-24.04", "bash", "-c",
            f"~/build/shirt_node_chain/crop_check '{wsl_img}' '{wsl_out}' {size} " + " ".join(f"{b[0]},{b[1]},{b[2]},{b[3]}" for _k, b in items)]
    subprocess.run(args, check=True, env={**os.environ, "MSYS_NO_PATHCONV": "1"}, stdin=subprocess.DEVNULL)
    frame = cv2.imread(str(path))
    for j, (k, b) in enumerate(items):
        node = cv2.imread(str(d / f"crop_{j}.png"))
        x0, y0, x1, y1 = (int(v) for v in b)
        sq = square(frame[max(0, y0):y1, max(0, x0):x1])
        area = cv2.resize(sq, (size, size), interpolation=cv2.INTER_AREA)
        lin = cv2.resize(sq, (size, size), interpolation=cv2.INTER_LINEAR)
        grey_node = (np.abs(node.astype(int) - 114).sum(2) == 0)
        grey_train = (np.abs(area.astype(int) - 114).sum(2) == 0)
        rows.append({"side": max(x1 - x0, y1 - y0), "area_mean": float(np.abs(node.astype(int) - area.astype(int)).mean()),
                     "area_max": int(np.abs(node.astype(int) - area.astype(int)).max()),
                     "lin_mean": float(np.abs(node.astype(int) - lin.astype(int)).mean()),
                     "pad_agree": float((grey_node == grey_train).mean())})
am = [r["area_mean"] for r in rows]
lines = [f"Problem D5: the node's classifier crop against the training side's, {len(rows)} detector boxes on version 3.2 batch a test stills, {size} px",
         f"against the training square scaled with area averaging (as the node scales): mean difference {np.mean(am):.3f} levels of 255 (largest per crop {max(am):.3f}); largest single pixel {max(r['area_max'] for r in rows)}",
         f"against the training square scaled bilinearly (the classifier's loader): mean difference {np.mean([r['lin_mean'] for r in rows]):.3f} levels",
         f"the padding (grey 114) in the same pixels: {100 * np.mean([r['pad_agree'] for r in rows]):.2f}% of pixels on average, worst crop {100 * min(r['pad_agree'] for r in rows):.2f}%",
         f"boxes {min(r['side'] for r in rows)}-{max(r['side'] for r in rows)} px on their long side"]
text = "\n".join(lines)
print(text)
out_txt.write_text(text + "\n", encoding="utf-8")
