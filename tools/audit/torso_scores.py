"""Score the torso crop (candidate C21) against the whole-person crop on the same people (test split only).

    python -I tools/audit/torso_scores.py TORSO_NAME WHOLE_NAME OUT.txt      e.g. cls_torso1_128 cls_v3.2_a_128

For every person in the torso pool's test split (people the detector boxed at least 200 px tall) that also has a
whole-person crop in its source batch (same scene, still and body), with every seed of both scoreboard entries:
  the whole-person classifier on the whole-person crop, the torso classifier on the torso crop, and the two combined
  as the node does (identity_rules.cpp more_certain: the answer with the lower "can't tell" share).
Reported by the person's role (the wearer, or anyone else) and view (front < 60, side 60-120, back >= 120 degrees from
facing the camera): the share called target (top answer), not target and can't tell. The wearer's rows are the gain;
everyone else's "called target" is the wrong-accept cost.
"""
import csv
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np
from ultralytics import YOLO

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
TORSO = SR / "synthetic_data" / "torso1_2026-12-10_upper_body" / "batches"
SOURCE = {"v3.2_a": SR / "synthetic_data" / "v3.2_2026-12-08_camera_grid" / "batches" / "a" / "crops",
          "v3.3_pilot1": SR / "synthetic_data" / "v3.3_2026-12-09_people_states" / "batches" / "pilot1" / "crops"}
BOARD = SR / "runs" / "audit" / "scoreboard"


def answers(name, paths):
    """seeds x people x (target, not, cant) probabilities."""
    out = []
    for seed in (1, 2, 3, 4, 5):
        w = BOARD / name / f"seed{seed}" / "weights" / "best.pt"
        if not w.exists():
            continue
        m, rows = YOLO(str(w)), []
        size = int(name.rsplit("_", 1)[1])
        for k in range(0, len(paths), 256):
            for r in m.predict([str(p) for p in paths[k:k + 256]], imgsz=size, device=0, verbose=False):
                idx = {v: kk for kk, v in r.names.items()}
                p = r.probs.data.cpu().numpy()
                rows.append([p[idx["target"]], p[idx["not_target"]], p[idx["cant_tell"]]])
        out.append(rows)
    return np.array(out)


def main():
    torso_name, whole_name, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    people = []
    for batch, src in SOURCE.items():
        whole = {r["file"]: r for r in csv.DictReader(open(src / "index.csv")) if r["file"] and r["split"] == "test"}
        for r in csv.DictReader(open(TORSO / batch / "crops" / "index.csv")):
            if r["file"] and r["split"] == "test" and r["file"] in whole:
                w = whole[r["file"]]
                people.append({"torso": TORSO / batch / "crops" / "test" / r["label"] / r["file"],
                               "whole": src / "test" / w["label"] / w["file"], "role": r["role"],
                               "view": abs(float(r["heading_to_camera_deg"])), "h": float(r["person_h_px"])})
    T = answers(torso_name, [p["torso"] for p in people])
    Wh = answers(whole_name, [p["whole"] for p in people])
    n = min(len(T), len(Wh))
    T, Wh = T[:n], Wh[:n]
    C = np.where((T[..., 2] < Wh[..., 2])[..., None], T, Wh)
    # target_only: the torso answer counts only when its top label is "target" (it may add "target", never "not target")
    Ct = np.where((T.argmax(-1) == 0)[..., None], T, Wh)
    # when_unsure: the torso answer counts only when the whole-person answer's top label is "can't tell" and the torso's
    # is "target" (it settles a back view the whole crop cannot read; it never overrides a clear answer)
    Cu = np.where(((Wh.argmax(-1) == 2) & (T.argmax(-1) == 0))[..., None], T, Wh)
    lines = [f"Torso crop {torso_name} against whole-person crop {whole_name}, {n} seeds each, {len(people)} test people at least 200 px tall",
             "rows: who | view | people | called target / not target / can't tell: whole-person crop | torso crop | combined, more certain | combined, torso adds only target | torso only when the whole crop can't tell"]
    for who, pick in (("the wearer", lambda p: p["role"] == "target"), ("anyone else", lambda p: p["role"] != "target"),
                      ("  same cloth, no print", lambda p: p["role"] == "blue_long_exact"), ("  another print", lambda p: p["role"] == "print_long")):
        for view, lo, hi in (("front", 0, 60), ("side", 60, 120), ("back", 120, 181), ("all", 0, 181)):
            k = np.array([pick(p) and lo <= p["view"] < hi for p in people])
            if k.sum() == 0:
                continue
            cells = []
            for A in (Wh, T, C, Ct, Cu):
                top = A[:, k, :].argmax(-1)
                cells.append(" / ".join(f"{100 * float((top == j).mean()):.0f}%" for j in range(3)))
            lines.append(f"{who} | {view} | {int(k.sum())} | " + " | ".join(cells))
    text = "\n".join(lines)
    print(text)
    out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
