"""Which stills raised which view on the real crops (finding 262).   python tools/audit/real_view_sets.py
Every comparison set of versions 3.6 and 3.7 counted on the real crops of the wearer by the labels in view_pose.csv (found: over the cut-off
that lets 2% of the real others through), then the wearer's rendered crops labelled target in the fixed tests by view. Test labels only."""
import csv, sys, os
import numpy as np
sys.path.insert(0, 'tools/audit')
import compare_versions as cv
S = str(cv.REPO / "sim/shirt_render/runs/audit/scoreboard") + "/"
f = "sources/downloads/real_2026-12-12/crops"
paths, kind, _ = cv.crops(f)
rows = [r for r in csv.DictReader(open(cv.REPO / f / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
L = {r["file"]: r for r in csv.DictReader(open(cv.REPO / "sources/downloads/real_2026-12-12/view_pose.csv", encoding="utf-8"))}
O = kind == 0; iw = np.where(kind == 1)[0]; lab = [L[rows[i]["file"]] for i in iw]
view = np.array([x["view"] for x in lab]); pose = np.array([x["pose"] for x in lab]); heart = np.array([x["heart"] for x in lab])
G = {"all": view != "", "front": view == "F", "side": view == "S", "back": view == "B", "not upright": pose != "U", "no heart": heart == "n"}
def found(name):
    Z = [np.load(f"{S}{name}/answers_seed{i}.npz")["real 12-12"] for i in range(1, 6)]
    return np.array([[100 * (z > np.sort(z[O])[::-1][int(.02 * O.sum())])[iw][m].mean() for m in G.values()] for z in Z])
print("found on the real crops of the wearer, %, mean of five runs (sd of the five in brackets for back views); averaged models after the slash")
print(f"{'set':22s} " + " ".join(f"{g:>12s}" for g in G))
for n in ("cls_p_base", "cls_p_all", "cls_p_pose", "cls_p_back", "cls_p_cover", "cls_q_swap", "cls_q_all_s25", "cls_q_all_s50", "cls_q_all", "cls_q_core", "cls_q_plain40", "cls_q_plain50", "cls_q_plain60", "cls_q_beside", "cls_q_close", "cls_q_follow"):
    a = found(n + "_192"); s = found(n + "_soup4_192").mean(0) if os.path.exists(S + n + "_soup4_192/answers_seed1.npz") else None
    print(f"{n:22s} " + " ".join(f"{a.mean(0)[k]:5.0f}" + (f"/{s[k]:3.0f}" if s is not None else "    ") + ("  " if g != "back" else "") for k, g in enumerate(G)) + f"   (back sd {a.std(0)[3]:.0f})")
# rendered back views labelled target in the fixed tests
print("\nrendered tests: the wearer's crops labelled target, found at 2% of that test's others (version 3.7 averaged / 3.2 averaged)")
for tname, folder in cv.RULES["fixed_tests"].items():
    p, k, _ = cv.crops(folder)
    R = [r for r in csv.DictReader(open(cv.REPO / folder / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
    if "heading_to_camera_deg" not in R[0]: print("  ", tname, "no heading"); continue
    h = np.array([abs(float(r["heading_to_camera_deg"] or 0)) for r in R]); side = np.array([float(r.get("side_px") or 0) for r in R]); out = []
    for n in ("cls_q_all_soup4_192", "cls_p_base_soup4_192"):
        Z = [np.load(f"{S}{n}/answers_seed{i}.npz")[tname] for i in range(1, 6)]
        fd = np.mean([z > np.sort(z[k == 0])[::-1][int(.02 * (k == 0).sum())] for z in Z], 0); out.append(fd)
    T = k == 1
    print(f"   {tname}: " + "; ".join(f"{nm} {int((T & m).sum())} crops {100 * out[0][T & m].mean():.0f}/{100 * out[1][T & m].mean():.0f}%" for nm, m in (("front", h < 60), ("side", (h >= 60) & (h < 120)), ("back", h >= 120), ("back 150-400 px", (h >= 120) & (side >= 150) & (side < 400))) if (T & m).sum()))
