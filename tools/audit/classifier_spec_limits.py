"""Audit check (2026-12-08): the saved version 3.1 classifier against the limits in docs/DATA_QUALITY_SPEC.md point 8,
on version 3.1 batch a's test and val splits: the model's top label by rule label, the share of clear crops answered
"can't tell" (limit 15%), the share of not-target and can't-tell crops called target (limit 2%; by top label and at the
model's 0.30 threshold), wrong accepts by what the not-target person wears, and the target person's crops by facing
direction. Read-only.

    python -I tools/audit/classifier_spec_limits.py
"""
import csv, os, sys
from collections import Counter
from pathlib import Path
os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np
from ultralytics import YOLO
REPO = Path(__file__).resolve().parents[2]; SR = REPO / "sim" / "shirt_render"
V31 = SR / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "batches" / "a" / "crops"
model = YOLO(str(SR / "runs" / "cls_v3.1_a" / "cls" / "weights" / "best.pt"))
def run(split):
    rows = [r for r in csv.DictReader(open(V31 / "index.csv")) if r["file"] and r["split"] == split]
    P = []
    for s in range(0, len(rows), 256):
        for r in model.predict([str(V31 / split / x["label"] / x["file"]) for x in rows[s:s + 256]], imgsz=128, device=0, verbose=False):
            names = r.names; P.append(r.probs.data.cpu().numpy())
    P = np.array(P); idx = {n: i for i, n in names.items()}
    top = np.array([names[int(i)] for i in P.argmax(1)]); lab = np.array([r["label"] for r in rows])
    print(f"== {split}: {len(rows)} crops")
    for l in ("target", "not_target", "cant_tell"):
        print(f"   rule label {l:10s} n={int((lab == l).sum()):4d}  model top label:", dict(Counter(top[lab == l])))
    clear = (lab == "target") | (lab == "not_target")
    print("   limit 'model answers can't tell on at most 15% of target/not-target crops':", round(float((top[clear] == "cant_tell").mean()), 3))
    nt = (lab == "not_target") | (lab == "cant_tell")
    print("   safety limit 'not-target or can't-tell crops called target at most 2%': top label", round(float((top[nt] == "target").mean()), 3),
          "| at threshold 0.30", round(float((P[nt, idx["target"]] >= 0.30).mean()), 3), f"(n={int(nt.sum())})")
    print("   overall top-label accuracy", round(float((top == lab).mean()), 3))
    # wrong accepts among not-target crops, by what the person wears (the index's role column)
    role = np.array([r["role"] for r in rows]); acc = P[:, idx["target"]] >= 0.30
    for ro in sorted(set(role[lab == "not_target"])):
        k = (lab == "not_target") & (role == ro)
        print(f"   not target, {ro:16s} n={int(k.sum()):3d} called target at 0.30: {int(acc[k].sum()):2d} ({float(acc[k].mean()):.3f})")
    # by heading for target-role people
    tr = np.array([r["target"] == "True" for r in rows]); head = np.array([abs(float(r["heading_to_camera_deg"])) for r in rows])
    for name, m in (("front <60", head < 60), ("side 60-120", (head >= 60) & (head < 120)), ("back >120", head >= 120)):
        k = tr & m
        print(f"   the target person, {name:12s} n={int(k.sum()):3d} model top:", dict(Counter(top[k])))
run("test"); run("val")
