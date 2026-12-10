"""Shirt classifier answers on the rendered test crops, sliced by what the crop index records, to find weak spots
(audit finding 85). Top answer over every seed of a scoreboard run.

    python -I tools/audit/slice_scores.py <scoreboard name, e.g. cls_v3.2_a_128> <imgsz> <out.txt>

Targets (crops labelled target): the share called target / not target / can't tell, by how much of the person is
visible, blur, noise, JPEG quality, loss of contrast, weather, light, place, and (version 3.3 pilot) body state and worn
things. Others (crops labelled not target): the share called target, by role, view, distance and weather.
Test splits of version 3.2 batch a and version 3.3 pilot1, read only.
"""
import csv, os, sys
from pathlib import Path
os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np
from ultralytics import YOLO

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
SETS = {"v3.2 test": SR / "synthetic_data/v3.2_2026-12-08_camera_grid/batches/a/crops",
        "v3.3 pilot test": SR / "synthetic_data/v3.3_2026-12-09_people_states/batches/pilot1/crops"}
name, imgsz, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
rows = []
for sname, crops in SETS.items():
    if not (crops / "index.csv").exists():
        continue
    for r in csv.DictReader(open(crops / "index.csv")):
        if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell"):
            r["path"] = str(crops / "test" / r["label"] / r["file"]); r["set"] = sname
            rows.append(r)
P = []
for seed in (1, 2, 3, 4, 5):
    w = SR / "runs/audit/scoreboard" / name / f"seed{seed}" / "weights" / "best.pt"
    if not w.exists():
        continue
    m = YOLO(str(w)); pr = []
    for k in range(0, len(rows), 256):
        for r in m.predict([x["path"] for x in rows[k:k + 256]], imgsz=imgsz, device=0, verbose=False):
            idx = {v: kk for kk, v in r.names.items()}; p = r.probs.data.cpu().numpy()
            pr.append([p[idx["target"]], p[idx["not_target"]], p[idx["cant_tell"]]])
    P.append(np.argmax(np.array(pr), 1))
P = np.array(P)                      # seeds x crops, top answer 0 target 1 not 2 cant
lab = np.array([r["label"] for r in rows])
def num(r, k, d=float("nan")):
    try: return float(r[k])
    except (ValueError, KeyError): return d
lines = [f"Shirt classifier {name} ({imgsz} px), {P.shape[0]} seeds; test crops: {int((lab == 'target').sum())} target, {int((lab == 'not_target').sum())} not target, {int((lab == 'cant_tell').sum())} can't tell"]
def targets(title, key, bins, numeric=True):
    lines.append(f"\nTARGETS by {title}: bin | crops | called target / not target / can't tell")
    for b in bins:
        if numeric:
            k = np.array([lab[i] == "target" and b[0] <= num(r, key) < b[1] for i, r in enumerate(rows)])
            label = f"{b[0]:g}-{b[1]:g}"
        else:
            k = np.array([lab[i] == "target" and (r.get(key) or "") == b for i, r in enumerate(rows)])
            label = b or "(none)"
        if k.sum() < 8: continue
        s = [float((P[:, k] == j).mean()) for j in range(3)]
        lines.append(f"  {label} | {int(k.sum())} | {100 * s[0]:.0f}% / {100 * s[1]:.0f}% / {100 * s[2]:.0f}%")
def others(title, key, bins, numeric=True, extra=None):
    lines.append(f"\nNOT-TARGET crops by {title}: bin | crops | called target (wrong accept) | called can't tell")
    for b in bins:
        if numeric:
            k = np.array([lab[i] == "not_target" and b[0] <= (extra(r) if extra else num(r, key)) < b[1] for i, r in enumerate(rows)])
            label = f"{b[0]:g}-{b[1]:g}"
        else:
            k = np.array([lab[i] == "not_target" and (r.get(key) or "") == b for i, r in enumerate(rows)])
            label = b or "(none)"
        if k.sum() < 8: continue
        lines.append(f"  {label} | {int(k.sum())} | {100 * float((P[:, k] == 0).mean()):.1f}% | {100 * float((P[:, k] == 2).mean()):.0f}%")
uniq = lambda key: sorted({r.get(key) or "" for r in rows})
targets("share of the person visible (ray cast)", "visible_raycast", [(0, .5), (.5, .7), (.7, .85), (.85, .95), (.95, 1.01)])
targets("share of the crop filled by other people", "overlap", [(0, .001), (.001, .05), (.05, .1), (.1, .21)])
targets("blur, px", "blur_px", [(0, .5), (.5, 2), (2, 4), (4, 8), (8, 30)])
targets("noise, levels of 255", "noise_255", [(0, .5), (.5, 1.5), (1.5, 3), (3, 10)])
targets("JPEG quality (0 = none)", "jpeg_q", [(0, 1), (1, 50), (50, 70), (70, 101)])
targets("loss of contrast", "contrast_loss", [(0, .02), (.02, .1), (.1, .25), (.25, 1.01)])
targets("fog transmittance", "transmittance", [(0, .6), (.6, .8), (.8, .95), (.95, 1.01)])
targets("weather", "weather", uniq("weather"), numeric=False)
targets("light", "light", uniq("light"), numeric=False)
targets("place", "scene", uniq("scene"), numeric=False)
targets("body state (version 3.3 pilot)", "state", uniq("state"), numeric=False)
targets("worn things (version 3.3 pilot)", "worn", uniq("worn"), numeric=False)
targets("person box side, px", "side_px", [(0, 60), (60, 80), (80, 120), (120, 170), (170, 250), (250, 2000)])
def group(title, pick_groups, want="target"):
    lines.append("")
    lines.append(f"{'TARGETS' if want == 'target' else 'NOT-TARGET crops'} by {title} (groups; every crop counted): group | crops | called target / not target / can't tell")
    for label, pick in pick_groups:
        k = np.array([lab[i] == want and pick(r) for i, r in enumerate(rows)])
        if k.sum() == 0:
            lines.append(f"  {label} | 0 | -"); continue
        sh = [float((P[:, k] == j).mean()) for j in range(3)]
        lines.append(f"  {label} | {int(k.sum())} | {100 * sh[0]:.0f}% / {100 * sh[1]:.0f}% / {100 * sh[2]:.0f}%")
UP = ("walk", "turn", "stand")
for want in ("target", "not_target"):
    group("body state", [("upright (walk, turn, stand)", lambda r: (r.get("state") or "") in UP),
                         ("crouch, sit, kneel or bend", lambda r: (r.get("state") or "") not in UP + ("",))], want)
    group("worn things", [("nothing worn", lambda r: not (r.get("worn") or "")),
                          ("a cap or beanie", lambda r: any(w in (r.get("worn") or "") for w in ("cap", "beanie"))),
                          ("a backpack, handbag or strap", lambda r: any(w in (r.get("worn") or "") for w in ("backpack", "handbag", "strap")))], want)
others("role", "role", uniq("role"), numeric=False)
others("view angle", None, [(0, 60), (60, 120), (120, 181)], extra=lambda r: abs(num(r, "heading_to_camera_deg")))
others("distance, m", "distance_m", [(0, 8), (8, 12), (12, 18), (18, 40)])
others("person box side, px", "side_px", [(0, 80), (80, 120), (120, 170), (170, 2000)])
others("weather", "weather", uniq("weather"), numeric=False)
others("light", "light", uniq("light"), numeric=False)
others("place", "scene", uniq("scene"), numeric=False)
# the same cloth without print, by view and size
lines.append("\nSAME CLOTH WITHOUT THE PRINT (blue_long_exact) called target, by view and size: bin | crops | wrong accept")
for vname, lo, hi in (("front", 0, 60), ("side", 60, 120), ("back", 120, 181)):
    for sname, a, b in (("under 120 px", 0, 120), ("120 px and more", 120, 5000)):
        k = np.array([lab[i] == "not_target" and r["role"] == "blue_long_exact" and lo <= abs(num(r, "heading_to_camera_deg")) < hi and a <= num(r, "side_px") < b for i, r in enumerate(rows)])
        if k.sum() >= 5:
            lines.append(f"  {vname}, {sname} | {int(k.sum())} | {100 * float((P[:, k] == 0).mean()):.1f}%")
text = "\n".join(lines)
print(text)
out.write_text(text + "\n", encoding="utf-8")
