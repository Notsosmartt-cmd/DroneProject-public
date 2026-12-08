"""Audit check (2026-12-08): how much does the node's classifier crop differ from the training crop?

Training and every Python score pad the person box to a square with grey (effects.square), so the whole person is in the
128 px input. The node (node/src/vision/detector.cpp, ShirtClassifier::classify) resizes the SHORT side of the box to 128
and cuts the centre square, so a standing person loses head and legs and is seen about 2-3 times larger. This script
scores the saved v3.1 classifier both ways on the same crops: as stored (padded square), and with the padding stripped,
short side resized to 128 and the centre square cut (the node's transform, without its 10% box margin, which the stored
crops do not have). Read-only.

    python -I tools/audit/classifier_crop_check.py
"""
import csv
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import cv2
import numpy as np
from ultralytics import YOLO

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
REAL = REPO / "sources" / "downloads" / "target_shirt_2026-12-03"
V31 = SR / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "batches" / "a" / "crops"
model = YOLO(str(SR / "runs" / "cls_v3.1_a" / "cls" / "weights" / "best.pt"))
THR = 0.30


def node_crop(im, size=128):
    keep = np.any(np.abs(im.astype(int) - 114) > 8, axis=2)
    cols, rows = np.flatnonzero(keep.mean(0) > 0.2), np.flatnonzero(keep.mean(1) > 0.2)
    if len(cols) and len(rows):
        im = im[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    h, w = im.shape[:2]
    k = size / min(h, w)
    r = cv2.resize(im, (max(size, int(w * k + 0.5)), max(size, int(h * k + 0.5))), interpolation=cv2.INTER_LINEAR)
    y, x = (r.shape[0] - size) // 2, (r.shape[1] - size) // 2
    return r[y:y + size, x:x + size].copy(), h / max(1, w)


def predict(images):
    P, names = [], None
    for s in range(0, len(images), 256):
        for r in model.predict(images[s:s + 256], imgsz=128, device=0, verbose=False):
            names = r.names
            P.append(r.probs.data.cpu().numpy())
    return np.array(P), names


def both(paths):
    stored = [cv2.imread(str(p)) for p in paths]
    node, aspect = zip(*(node_crop(im) for im in stored))
    Ps, names = predict(stored)
    Pn, _ = predict(list(node))
    return Ps, Pn, names, np.array(aspect)


def main():
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(REAL / "views.csv"))}
    real = sorted(REAL / "labels" / "crops" / "target" / r["crop"] for r in csv.DictReader(open(REAL / "labels" / "index.csv"))
                  if r["status"] == "target" and r["shirt_in_box"] == "1")
    Ps, Pn, names, asp = both(real)
    ti = {n: i for i, n in names.items()}["target"]
    v = np.array([views.get(p.name, "unknown") for p in real])
    print("box height / width, real crops: median %.2f (10th-90th pct %.2f-%.2f)" % (np.median(asp), np.percentile(asp, 10), np.percentile(asp, 90)))
    print("REAL target crops accepted at 0.30   padded square (as trained) | node's centre crop")
    print("  all   %3d   %.3f | %.3f" % (len(real), (Ps[:, ti] >= THR).mean(), (Pn[:, ti] >= THR).mean()))
    for name in ("front", "side", "back", "bent"):
        m = v == name
        tops = Counter(names[int(i)] for i in Pn[m].argmax(1))
        print("  %-5s %3d   %.3f | %.3f   node-crop top labels %s" % (name, m.sum(), (Ps[m, ti] >= THR).mean(), (Pn[m, ti] >= THR).mean(), dict(tops)))
    rows = [r for r in csv.DictReader(open(V31 / "index.csv")) if r["file"] and r["split"] == "test"]
    Ps, Pn, names, asp = both([V31 / "test" / r["label"] / r["file"] for r in rows])
    lab = np.array([r["label"] for r in rows])
    print("box height / width, v3.1 test crops: median %.2f" % np.median(asp))
    print("V3.1 TEST split                      padded square | node's centre crop")
    for l, what in (("target", "targets found"), ("not_target", "not target accepted"), ("cant_tell", "can't tell called target")):
        m = lab == l
        print("  %-26s %3d   %.3f | %.3f" % (what, m.sum(), (Ps[m, ti] >= THR).mean(), (Pn[m, ti] >= THR).mean()))
    top_s = np.array([names[int(i)] for i in Ps.argmax(1)])
    top_n = np.array([names[int(i)] for i in Pn.argmax(1)])
    print("  top-label accuracy               %.3f | %.3f" % ((top_s == lab).mean(), (top_n == lab).mean()))
    print("  answers that change between the two crops: %.1f%%" % (100 * (top_s != top_n).mean()))


if __name__ == "__main__":
    main()
