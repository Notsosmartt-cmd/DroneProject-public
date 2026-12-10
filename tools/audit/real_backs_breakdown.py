"""Audit check (2026-12-08): which real crops do the classifiers call "not target", and is it the same crops every time?

Scores the saved version 3.1 model and every seed model that exists (baseline runs/audit/seed<N>, relabelled
runs/audit/relabel/seed<N>) on the real target crops, then breaks the top label down by video (IMG_2415 through clear
glass, IMG_2416 through hazy glass), by view and by the person's height in the original frame, and counts how many back
crops get the same answer from nearly every model. Read-only; real footage is test only.

    python -I tools/audit/real_backs_breakdown.py
"""
import csv
import os
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from classifier_rescore import OUT, REAL, probs  # noqa: E402

from ultralytics import YOLO  # noqa: E402

rows = [r for r in csv.DictReader(open(REAL / "labels" / "index.csv")) if r["status"] == "target" and r["shirt_in_box"] == "1"]
rows.sort(key=lambda r: r["crop"])
views = {r["crop"]: r["view"] for r in csv.DictReader(open(REAL / "views.csv"))}
paths = [REAL / "labels" / "crops" / "target" / r["crop"] for r in rows]
view = [views.get(r["crop"], "unknown") for r in rows]
video = [r["video"] for r in rows]
rel_h = [float(r["box_h_px"]) / float(r["img_h"]) for r in rows]          # the person's height as a share of the frame

models = {"saved v3.1": SR / "runs" / "cls_v3.1_a" / "cls" / "weights" / "best.pt"}
for s in range(1, 6):
    for arm, p in (("baseline", OUT / f"seed{s}" / "weights" / "best.pt"), ("relabelled", OUT / "relabel" / f"seed{s}" / "weights" / "best.pt")):
        if p.exists():
            models[f"{arm} {s}"] = p
tops = {}
for name, w in models.items():
    p, names = probs(YOLO(str(w)), paths)
    tops[name] = [names[int(i)] for i in p.argmax(1)]
print(f"{len(models)} models: {', '.join(models)}; {len(rows)} real target crops")

print("\n== top label by video and view, all models pooled (target / can't tell / not target, % of answers)")
for vid, what in (("v2415", "IMG_2415, clear glass"), ("v2416", "IMG_2416, hazy glass")):
    for v in ("front", "side", "back", "bent"):
        k = [i for i in range(len(rows)) if video[i] == vid and view[i] == v]
        if not k:
            continue
        c = Counter(tops[m][i] for m in models for i in k)
        n = sum(c.values())
        print(f"   {what:22s} {v:5s} crops={len(k):3d}  {c['target'] / n:5.0%} / {c['cant_tell'] / n:5.0%} / {c['not_target'] / n:5.0%}   "
              f"person height in frame, median {statistics.median(rel_h[i] for i in k):.1%}")

back = [i for i in range(len(rows)) if view[i] == "back"]
share_nt = {i: sum(tops[m][i] == "not_target" for m in models) / len(models) for i in back}
share_t = {i: sum(tops[m][i] == "target" for m in models) / len(models) for i in back}
print(f"\n== the {len(back)} real back crops: how often each is called 'not target' across the {len(models)} models")
bands = Counter("by 80% of models or more" if s >= 0.8 else "by 20% or fewer" if s <= 0.2 else "in between" for s in share_nt.values())
print("   called 'not target':", dict(bands))
print("   called 'target':    ", dict(Counter("by 80% of models or more" if s >= 0.8 else "by 20% or fewer" if s <= 0.2 else "in between" for s in share_t.values())))
by_vid = defaultdict(list)
for i in back:
    by_vid[video[i]].append(share_nt[i])
for vid, x in sorted(by_vid.items()):
    print(f"   {vid}: {len(x)} back crops, mean share of models answering 'not target' {statistics.mean(x):.0%}")
order = sorted(back, key=lambda i: rel_h[i])
third = len(order) // 3
for name, part in (("smallest third", order[:third]), ("middle third", order[third:2 * third]), ("largest third", order[2 * third:])):
    print(f"   {name:14s} person height {min(rel_h[i] for i in part):.1%}-{max(rel_h[i] for i in part):.1%} of the frame: "
          f"'not target' {statistics.mean(share_nt[i] for i in part):.0%}, 'target' {statistics.mean(share_t[i] for i in part):.0%} of answers")
always = sorted(rows[i]["crop"] for i in back if share_nt[i] >= 0.8)
print(f"   back crops called 'not target' by 80% of models or more ({len(always)}):", ", ".join(always))

# the saved model with the training crop (padded square) and with the node's centre crop (torso about twice as large)
import cv2  # noqa: E402
from classifier_crop_check import THR, node_crop, predict  # noqa: E402  (loads the saved version 3.1 model)

stored = [cv2.imread(str(p)) for p in paths]
Ps, names = predict(stored)
Pn, _ = predict([node_crop(im)[0] for im in stored])
ti = {n: i for i, n in names.items()}
print(f"\n== saved version 3.1 model at {THR:.2f}: padded square (as trained) against the node's centre crop, by video and view")
print(f"   {'':22s} {'':5s} {'':9s} {'accepted':>20s}   {'top label not target':>24s}")
for vid, what in (("v2415", "IMG_2415, clear glass"), ("v2416", "IMG_2416, hazy glass")):
    for v in ("front", "side", "back"):
        k = [i for i in range(len(rows)) if video[i] == vid and view[i] == v]
        acc = [float((P[k][:, ti["target"]] >= THR).mean()) for P in (Ps, Pn)]
        nt = [float((P[k].argmax(1) == ti["not_target"]).mean()) for P in (Ps, Pn)]
        print(f"   {what:22s} {v:5s} crops={len(k):3d} {acc[0]:9.0%} -> {acc[1]:6.0%}   {nt[0]:13.0%} -> {nt[1]:6.0%}")
