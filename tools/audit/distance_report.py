"""Camera distance in the training data, against the follow (wiki page plan/data-camera-distance; the owner's request
of 2026-12-10: be aware of the follow distance during data creation and track its effect on training).

    python -I tools/audit/distance_report.py OUT.txt POOL/BATCH [POOL/BATCH ...] [--model NAME SIZE ...]

For each batch (e.g. v3.2/a, v3.5/pilot1), from its crops/index.csv:
  - the share of the wearer's crops (and of everyone's) in each band of distance from the camera, beside the share of
    follow time the drone spent at that distance (sim/shirt_render/flown_v35.json, from the Gazebo follows at the goal);
  - the same for the camera's height above the person's feet;
  - the wearer's back views by distance (the follow sees the back about 80% of the time).
With --model NAME SIZE (a scoreboard entry and its input size, e.g. cls_v3.2_a_128 128), every seed of that model on the
batch's test split, by distance band: the wearer called target / not target / can't tell, and everyone else called target.
Distances are the person's own distance from the camera (index.csv distance_m), not the grid's distance to the group.
"""
import csv
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
BANDS = [(0, 2), (2, 3), (3, 4), (4, 6), (6, 10), (10, 20), (20, 1000)]
HBANDS = [(0, 2), (2, 3), (3, 4), (4, 6), (6, 9), (9, 100)]
GOAL = "the goal: 2.5 m behind at 2 m up is 3.2 m from the camera"


def band_name(b):
    return f"{b[0]:g}-{b[1]:g} m" if b[1] < 1000 else f"{b[0]:g} m+"


def flown_shares():
    d = json.loads((SR / "flown_v35.json").read_text(encoding="utf-8"))
    dist, hgt = [0.0] * len(BANDS), [0.0] * len(HBANDS)
    for r in d["joint"]:
        lo, hi = (float(v) for v in r["distance_m"].split("-"))
        mid = (lo + hi) / 2
        for k, b in enumerate(BANDS):
            if b[0] <= mid < b[1]:
                dist[k] += r["share"]
        hlo, hhi = (float(v) for v in r["camera_height_m"].split("-"))
        hm = (hlo + hhi) / 2
        for k, b in enumerate(HBANDS):
            if b[0] <= hm < b[1]:
                hgt[k] += r["share"]
    return dist, hgt


def rows_of(spec):
    pool, batch = spec.split("/")
    reg = json.loads((SR / "data_pools.json").read_text(encoding="utf-8"))["pools"]
    crops = SR / reg[pool]["path"] / "batches" / batch / "crops"
    return crops, [r for r in csv.DictReader(open(crops / "index.csv")) if r.get("file")]


def num(r, k):
    try:
        return float(r[k])
    except (KeyError, ValueError):
        return float("nan")


def main():
    a = sys.argv[1:]
    out = Path(a[0])
    models = []
    if "--model" in a:
        i = a.index("--model")
        models = [(a[j], int(a[j + 1])) for j in range(i + 1, len(a), 2)]
        a = a[:i]
    specs = a[1:]
    fd, fh = flown_shares()
    lines = [f"Camera distance in the training data against the follow ({GOAL}). Follow time: the Gazebo follows at the goal (flown_v35.json)."]
    for spec in specs:
        crops, rows = rows_of(spec)
        wearer = [r for r in rows if r["role"] == "target"]
        lines += ["", f"== {spec}: {len(rows)} crops, {len(wearer)} of the wearer",
                  "distance from the camera | follow time | wearer's crops | everyone's crops | wearer's back views (120 deg+)"]
        for k, b in enumerate(BANDS):
            w = [r for r in wearer if b[0] <= num(r, "distance_m") < b[1]]
            e = [r for r in rows if b[0] <= num(r, "distance_m") < b[1]]
            bk = [r for r in w if abs(num(r, "heading_to_camera_deg")) >= 120]
            lines.append(f"{band_name(b)} | {100 * fd[k]:.0f}% | {100 * len(w) / max(1, len(wearer)):.0f}% ({len(w)}) | "
                         f"{100 * len(e) / max(1, len(rows)):.0f}% | {len(bk)}")
        lines.append("camera height above the feet | follow time | wearer's crops")
        for k, b in enumerate(HBANDS):
            w = [r for r in wearer if b[0] <= num(r, "camera_height_m") < b[1]]
            lines.append(f"{band_name(b)} | {100 * fh[k]:.0f}% | {100 * len(w) / max(1, len(wearer)):.0f}% ({len(w)})")
        for name, size in models:
            lines += _model_lines(name, size, crops, rows)
    text = "\n".join(lines)
    print(text)
    out.write_text(text + "\n", encoding="utf-8")


def _model_lines(name, size, crops, rows):
    os.environ.setdefault("YOLO_OFFLINE", "True")
    import numpy as np
    from ultralytics import YOLO
    test = [r for r in rows if r["split"] == "test"]
    paths = [str(crops / "test" / r["label"] / r["file"]) for r in test]
    tops = []
    for seed in (1, 2, 3, 4, 5):
        w = SR / "runs" / "audit" / "scoreboard" / name / f"seed{seed}" / "weights" / "best.pt"
        if not w.exists():
            continue
        m, t = YOLO(str(w)), []
        for k in range(0, len(paths), 256):
            for r in m.predict(paths[k:k + 256], imgsz=size, device=0, verbose=False):
                idx = {v: kk for kk, v in r.names.items()}
                p = r.probs.data.cpu().numpy()
                t.append(int(np.argmax([p[idx["target"]], p[idx["not_target"]], p[idx["cant_tell"]]])))
        tops.append(t)
    if not tops:
        return ["", f"model {name}: no trained seeds found, skipped"]
    T = np.array(tops)
    out = ["", f"model {name} ({len(T)} seeds) on the test split, by distance from the camera:",
           "distance | wearer's crops | wearer: target / not target / can't tell | others' crops | others called target"]
    for b in BANDS:
        kw = np.array([r["role"] == "target" and b[0] <= num(r, "distance_m") < b[1] for r in test])
        ko = np.array([r["role"] != "target" and b[0] <= num(r, "distance_m") < b[1] for r in test])
        if kw.sum() + ko.sum() == 0:
            continue
        cw = " / ".join(f"{100 * float((T[:, kw] == j).mean()):.0f}%" for j in range(3)) if kw.sum() else "-"
        co = f"{100 * float((T[:, ko] == 0).mean()):.1f}%" if ko.sum() else "-"
        out.append(f"{band_name(b)} | {int(kw.sum())} | {cw} | {int(ko.sum())} | {co}")
    return out


if __name__ == "__main__":
    main()
