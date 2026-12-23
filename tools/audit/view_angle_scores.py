"""Shirt classifier answers on rendered target crops by view angle, look-down angle and person size (audit finding 80).

Usage: python -I tools/audit/view_angle_scores.py <scoreboard name, e.g. cls_v3.2_a_128> <imgsz> <out.txt>
Scores the test-split target crops of version 3.2 batch a and version 3.3 pilot1 with every seed of the scoreboard run.
"""
import csv, json, math, os, sys
from pathlib import Path
os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np
from ultralytics import YOLO

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim/shirt_render"
SETS = {"v3.2 test": SR / "synthetic_data/v3.2_2026-12-08_camera_grid/batches/a/crops",
        "v3.3 pilot test": SR / "synthetic_data/v3.3_2026-12-09_people_states/batches/pilot1/crops"}
MODEL_DIR = SR / "runs/audit/scoreboard" / sys.argv[1]
IMGSZ = int(sys.argv[2])
OUT = Path(sys.argv[3])
rows = []
for name, crops in SETS.items():
    if not (crops / "index.csv").exists():
        continue
    for r in csv.DictReader(open(crops / "index.csv")):
        if r["file"] and r["split"] == "test" and r["target"] == "True" and r["role"] == "target":
            r["path"] = str(crops / "test" / r["label"] / r["file"]); r["set"] = name
            rows.append(r)
print(len(rows), "target crops", flush=True)
res = {}
for seed in (1, 2, 3, 4, 5):
    w = MODEL_DIR / f"seed{seed}" / "weights" / "best.pt"
    if not w.exists():
        continue
    m = YOLO(str(w))
    P = []
    names = None
    for k in range(0, len(rows), 256):
        for r in m.predict([x["path"] for x in rows[k:k + 256]], imgsz=IMGSZ, device=0, verbose=False):
            names = r.names; P.append(r.probs.data.cpu().numpy())
    idx = {v: k for k, v in names.items()}
    P = np.array(P)
    res[seed] = P[:, [idx["target"], idx["not_target"], idx["cant_tell"]]]
    print("seed", seed, "done", flush=True)
def geo(r):
    h, dist = float(r["camera_height_m"]), float(r["distance_m"])
    d = math.sqrt(max(dist * dist - h * h, 0.25))
    return h, d, math.degrees(math.atan2(h - 1.3, d))
out = {"n": len(rows), "seeds": list(res), "bins": {}}
def table(title, key, edges, fmt):
    lines = [f"\n{title}", "bin | crops | top answer target / not target / can't tell (mean over seeds) | seed 1 alone"]
    for lo, hi in zip(edges[:-1], edges[1:]):
        k = np.array([lo <= key(r) < hi for r in rows])
        if k.sum() == 0:
            continue
        shares = []
        for s, P in res.items():
            top = np.argmax(P[k], 1)
            shares.append([float((top == j).mean()) for j in range(3)])
        mean = np.mean(shares, 0)
        s1 = shares[0]
        lines.append(f"{fmt(lo, hi)} | {int(k.sum())} | {100*mean[0]:.0f}% / {100*mean[1]:.0f}% / {100*mean[2]:.0f}% | {100*s1[0]:.0f} / {100*s1[1]:.0f} / {100*s1[2]:.0f}")
        out["bins"].setdefault(title, []).append({"bin": [lo, hi], "n": int(k.sum()), "mean": [round(x, 3) for x in mean], "seed1": [round(x, 3) for x in s1]})
    return "\n".join(lines)
txt = [f"Shirt classifier {sys.argv[1]} ({IMGSZ} px), seeds {list(res)}; {len(rows)} rendered target crops (test splits: " + ", ".join(sorted({r['set'] for r in rows})) + ")"]
txt.append(table("View angle (0 = facing the camera, 180 = back to it)", lambda r: abs(float(r["heading_to_camera_deg"])), [0, 30, 60, 90, 120, 150, 181], lambda a, b: f"{a:.0f}-{min(b,180):.0f} deg"))
back = lambda r: abs(float(r["heading_to_camera_deg"])) >= 120
txt.append(table("Look-down angle to the chest, all views", lambda r: geo(r)[2], [-10, 10, 20, 30, 40, 60, 90], lambda a, b: f"{a:.0f}-{b:.0f} deg"))
rows_all = rows
for label, sel in (("front (under 60 deg)", lambda r: abs(float(r["heading_to_camera_deg"])) < 60),
                   ("side (60-120 deg)", lambda r: 60 <= abs(float(r["heading_to_camera_deg"])) < 120),
                   ("back (120 deg and more)", back)):
    rows = [r for r in rows_all if sel(r)]
    keep = [i for i, r in enumerate(rows_all) if sel(r)]
    saved = res
    res = {s: P[keep] for s, P in saved.items()}
    txt.append(table(f"Look-down angle to the chest, {label}", lambda r: geo(r)[2], [-10, 10, 20, 30, 40, 60, 90], lambda a, b: f"{a:.0f}-{b:.0f} deg"))
    txt.append(table(f"Camera height over horizontal distance, {label}", lambda r: geo(r)[0] / geo(r)[1], [0, 0.2, 0.35, 0.5, 0.7, 1.0, 3.0], lambda a, b: f"{a:.2f}-{b:.2f}"))
    txt.append(table(f"Person box side in the render (px), {label}", lambda r: float(r["side_px"]), [0, 80, 120, 170, 250, 2000], lambda a, b: f"{a:.0f}-{b:.0f} px"))
    res = saved
rows = rows_all
s = "\n".join(txt)
print(s)
OUT.write_text(s + "\n", encoding="utf-8")
OUT.with_suffix(".json").write_text(json.dumps(out, indent=1))
