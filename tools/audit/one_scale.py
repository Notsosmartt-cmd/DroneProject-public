"""Bring a shirt model's answers to the scale of the model on the drone before it goes through the lock (version 3.7 row A3).

    python -I tools/audit/one_scale.py OUT_NAME WEIGHTS IMGSZ        e.g. all_soup sim/shirt_render/runs/audit/scoreboard/cls_p_all_soup5_192/seed1/weights/best.pt 192

The node's lock adds up, per answer, clip(ln(p_target / p_not)) with fixed numbers (lock at +4, drop at -6) set with today's
model (version 3.2 a, 128 px, run 1). A model trained otherwise answers on another scale: the same lock numbers then mean
another strictness, so a comparison in the chain is unfair (finding 220, finding 224). Here the new model's ln(p_target/p_not)
is shifted by one number so that, on the same rendered validation crops (version 3.6's val1 and version 3.2's validation: the
cls_p_* recipes' own), the value that 2% of other people's crops pass is today's model's. The shift is put into the last
layer's bias (half onto "target", half off "not target"), the weights written to sources/downloads/yolo/scaled/OUT_NAME.pt
and exported for the node (ncnn, IMGSZ). Rendered crops only; nothing is picked on real pictures.

    python -I tools/audit/one_scale.py --stretch OUT_NAME WEIGHTS IMGSZ

The shift moves every person's answer by the same amount, and the lock adds the answers up, so strangers gather evidence too
(finding 235). --stretch instead multiplies the last layer (weights and bias) by one number T, chosen so that the spread of
ln(p_target/p_not) over the same rendered validation crops, the wearer's and the others', is today's model's: an averaged
model answers flatter than a single run, and this gives it back today's confidence without moving its zero.
"""
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np

REPO = Path(__file__).resolve().parents[2]
SD = REPO / "sim/shirt_render/synthetic_data"
VAL = [SD / "v3.6_2026-12-15_real_look_and_cover/batches/val1/crops", SD / "v3.2_2026-12-08_camera_grid/batches/a/crops"]
TODAY = (REPO / "sim/shirt_render/runs/audit/scoreboard/cls_v3.2_a_128/seed1/weights/best.pt", 128)
OUT = REPO / "sources/downloads/yolo/scaled"
RATE = 0.02


def others():
    o = []
    for f in VAL:
        o += sorted((f / "val" / "not_target").glob("*.jpg"))
        o += [f / "val" / "cant_tell" / r["file"] for r in csv.DictReader(open(f / "index.csv", encoding="utf-8"))
              if r["split"] == "val" and r["file"] and r["label"] == "cant_tell" and r.get("target") != "True"]
    return o


def wearers():
    return [x for f in VAL for x in sorted((f / "val" / "target").glob("*.jpg"))]


def llr(weights, imgsz, paths):
    from ultralytics import YOLO
    m = YOLO(str(weights))
    ti = next(i for i, n in m.names.items() if n == "target"); ni = next(i for i, n in m.names.items() if n == "not_target")
    out = []
    for i in range(0, len(paths), 64):
        for r in m.predict([str(x) for x in paths[i:i + 64]], imgsz=imgsz, device="cpu", verbose=False):
            p = r.probs.data.cpu().numpy()
            out.append(np.log(max(p[ti], 1e-6) / max(p[ni], 1e-6)))
    return np.array(out), m.names


def cut(x):
    return float(np.sort(x)[::-1][int(RATE * len(x))])


def main(name, weights, imgsz):
    import torch
    from ultralytics import YOLO
    torch.set_num_threads(4)
    paths = others()
    ref, _ = llr(*TODAY, paths)
    new, names = llr(Path(weights), imgsz, paths)
    shift = cut(ref) - cut(new)
    ck = torch.load(weights, map_location="cpu", weights_only=False)
    ti = next(i for i, n in names.items() if n == "target"); ni = next(i for i, n in names.items() if n == "not_target")
    for key in ("model", "ema"):
        m = ck.get(key)
        if m is None:
            continue
        b = m.model[-1].linear.bias
        with torch.no_grad():
            b[ti] += shift / 2
            b[ni] -= shift / 2
    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / f"{name}.pt"
    torch.save(ck, dst)
    after, _ = llr(dst, imgsz, paths)
    info = {"weights": str(weights), "imgsz": imgsz, "others": len(paths), "today_cut": cut(ref), "cut_before": cut(new),
            "shift": shift, "cut_after": cut(after)}
    print(json.dumps(info, indent=1))
    assert abs(info["cut_after"] - info["today_cut"]) < 0.15, "the shift did not land on today's scale"
    (OUT / f"{name}.json").write_text(json.dumps(info, indent=1))
    export(dst, imgsz)


def stretch(name, weights, imgsz):
    import torch
    torch.set_num_threads(4)
    paths = others() + wearers()
    ref, _ = llr(*TODAY, paths)
    new, _ = llr(Path(weights), imgsz, paths)
    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / f"{name}.pt"
    t, after = 1.0, new
    for _ in range(4):                     # the answers saturate, so T is found in a few passes, not in one
        t *= float(np.std(ref) / np.std(after))
        ck = torch.load(weights, map_location="cpu", weights_only=False)
        for key in ("model", "ema"):
            m = ck.get(key)
            if m is None:
                continue
            lin = m.model[-1].linear
            with torch.no_grad():
                lin.weight *= t
                lin.bias *= t
        torch.save(ck, dst)
        after, _ = llr(dst, imgsz, paths)
        if abs(np.std(after) / np.std(ref) - 1) < 0.03:
            break
    info = {"weights": str(weights), "imgsz": imgsz, "crops": len(paths), "stretch": t, "spread_today": float(np.std(ref)),
            "spread_before": float(np.std(new)), "spread_after": float(np.std(after)),
            "cut_today": cut(ref[:len(others())]), "cut_after": cut(after[:len(others())])}
    print(json.dumps(info, indent=1))
    assert abs(info["spread_after"] / info["spread_today"] - 1) < 0.1, "the stretch did not land on today's spread"
    (OUT / f"{name}.json").write_text(json.dumps(info, indent=1))
    export(dst, imgsz)


def export(weights, imgsz):
    """The node's format. ncnn and pnnx are not in this PC's Python; NCNN_PKGS names a folder holding only those two packages
    (pip install --target, then the two packages and their dist-info copied out, so torch and numpy stay the system's)."""
    from ultralytics import YOLO
    pk = os.environ.get("NCNN_PKGS")
    if pk:
        sys.path.insert(0, pk)
    YOLO(str(weights)).export(format="ncnn", imgsz=imgsz)
    print(f"exported: {Path(weights).with_suffix('').as_posix()}_ncnn_model")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--export":          # export a shifted model again:  --export WEIGHTS IMGSZ
        export(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) == 5 and sys.argv[1] == "--stretch":
        stretch(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    elif len(sys.argv) == 4:
        main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    else:
        sys.exit(__doc__)
