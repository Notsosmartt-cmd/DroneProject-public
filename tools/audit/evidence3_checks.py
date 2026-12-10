"""The checks a three-label pool owes before training (docs/DATA_POOLS.md rule 7; DATA_QUALITY_SPEC points 5, 9, 10).

The project's audit tools (data_audit.py, kfold_scores.py, cleanlab_crops.py, learning_curve.py) were written for the
two-class version 1 crops. This does the same checks on a batch labelled target / not target / can't tell:

    python -I tools/audit/evidence3_checks.py nearcopy BATCH_DIR OUT_DIR
    python -I tools/audit/evidence3_checks.py kfold    BATCH_DIR OUT_DIR [--folds 5]
    python -I tools/audit/evidence3_checks.py cleanlab OUT_DIR
    python -I tools/audit/evidence3_checks.py curve    BATCH_DIR OUT_DIR [--fractions 0.25,0.5,1.0] [--seeds 1,2]

nearcopy  256-bit difference hash of every crop; a test (or val) crop with a training crop at most 10 bits away has a
          training twin. Spec point 5: test crops must not have training twins more often than training crops have twins
          among themselves (other stills only; crops of the same still are near-copies by nature).
kfold     out-of-fold three-class scores for every training crop: training stills are split into folds by still, a model is
          trained on the other folds (train_classifier.py's settings, the pool's own val split for early stopping) and
          scores the held-out fold. Writes OUT_DIR/oof.csv.
cleanlab  confident-learning label issues on the out-of-fold scores (cleanlab.filter.find_label_issues); spec point 9 asks
          for under 1% flagged, the flagged crops looked at by eye. Writes OUT_DIR/cleanlab.json and a sheet of the 48 worst.
curve     the recipe's training stills cut to 25, 50 and 100% (by still), trained and scored on the test split; spec point
          10: render more only if the curve still rises. Writes OUT_DIR/curve.json.
Training reads hard-link views of the pool (no copies, nothing written into the pool). Outputs are for git-ignored folders.
"""
import csv
import json
import os
import random
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np

REPO = Path(__file__).resolve().parents[2]
BASE = REPO / "sources" / "downloads" / "yolo" / "yolo11n-cls.pt"
CLASSES = ("cant_tell", "not_target", "target")
TRAIN = dict(imgsz=128, epochs=25, patience=8, batch=256, device=0, workers=4, pretrained=True, amp=False, plots=False,
             hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5, degrees=5.0, verbose=False)


def rows_of(batch):
    crops = batch / "crops"
    rows = [r for r in csv.DictReader(open(crops / "index.csv")) if r["file"]]
    for r in rows:
        r["path"] = str(crops / r["split"] / r["label"] / r["file"])
    return rows


def dhash(path, side=16):
    """256-bit difference hash of the crop as stored (padded square), and a mask of the comparisons that fall wholly in
    the flat padding prepare_v3.py adds. Found 2026-12-09: on version 3.2's thin, far crops those always-equal padding bits
    made different people in different places look like near-copies; nearcopy() leaves them out of the distance."""
    from PIL import Image
    im = Image.open(path).convert("L")
    a = np.asarray(im.resize((side + 1, side), Image.BILINEAR), dtype=np.int16)
    full = np.asarray(im, dtype=np.int16)
    pad = int(np.median(np.concatenate([full[:2, :2].ravel(), full[:2, -2:].ravel(), full[-2:, :2].ravel(), full[-2:, -2:].ravel()])))
    flat = np.abs(a - pad) <= 3
    return np.packbits((a[:, 1:] > a[:, :-1]).ravel()), np.packbits((flat[:, 1:] & flat[:, :-1]).ravel())


def distances(bits_a, mask_a, bits, mask):
    """Hash distance from one crop to many, counted over comparisons not wholly in padding in both crops, scaled to 256."""
    valid = ~(mask_a & mask)
    n = np.maximum(valid.sum(1), 32)
    return np.count_nonzero((bits != bits_a) & valid, axis=1) * 256.0 / n


def nearcopy(batch, out):
    rows = rows_of(batch)
    hashed = [dhash(r["path"]) for r in rows]
    bits = np.unpackbits(np.array([h[0] for h in hashed]), axis=1).astype(bool)
    pads = np.unpackbits(np.array([h[1] for h in hashed]), axis=1).astype(bool)
    stills = np.array([f"{r['scene']}/{r['still']}" for r in rows])
    split = np.array([r["split"] for r in rows])
    tr = np.flatnonzero(split == "train")
    res = {}
    for name in ("train", "val", "test"):
        idx = np.flatnonzero(split == name)
        twins, nearest, by_scene, by_label, of_scene = 0, [], {}, {}, {}
        for i in idx:
            d = distances(bits[i], pads[i], bits[tr], pads[tr])
            d = np.where(stills[tr] == stills[i], 999, d)            # other stills only
            m = int(round(float(d.min()))) if len(d) else 999
            nearest.append(m)
            twins += m <= 10
            sc, lb = rows[i]["scene"], rows[i]["label"]
            of_scene[sc] = of_scene.get(sc, 0) + 1
            if m <= 10:
                by_scene[sc] = by_scene.get(sc, 0) + 1
                by_label[lb] = by_label.get(lb, 0) + 1
        res[name] = {"crops": int(len(idx)), "with a training twin (other stills, at most 10 of 256 bits)": int(twins),
                     "share": round(twins / max(1, len(idx)), 4), "nearest distance median": float(np.median(nearest)) if nearest else None,
                     "twins by scene (twins / crops)": {s: f"{by_scene.get(s, 0)} / {n}" for s, n in sorted(of_scene.items())},
                     "twins by label": by_label}
    res["spec point 5"] = ("pass" if res["test"]["share"] <= res["train"]["share"] else "fail") + \
        f": test {res['test']['share']} against train {res['train']['share']}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "nearcopy.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def link_view(target_dir, train_rows, val_rows):
    if target_dir.exists():
        shutil.rmtree(target_dir)
    for role, rows in (("train", train_rows), ("val", val_rows)):
        for r in rows:
            dst = target_dir / role / r["label"] / f"{r['scene']}__{r['file']}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(r["path"], dst)
    sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
    from train_classifier import balance
    return balance(target_dir / "train")


def probs(model, paths, imgsz=128):
    out = []
    for s in range(0, len(paths), 256):
        for r in model.predict(paths[s:s + 256], imgsz=imgsz, device=0, verbose=False):
            p = r.probs.data.cpu().numpy()
            out.append([float(p[[k for k, v in r.names.items() if v == c][0]]) for c in CLASSES])
    return np.array(out)


def kfold(batch, out, folds=5):
    from ultralytics import YOLO
    rows = rows_of(batch)
    train = [r for r in rows if r["split"] == "train"]
    val = [r for r in rows if r["split"] == "val"]
    stills = sorted({(r["scene"], r["still"]) for r in train})
    random.Random(0).shuffle(stills)
    fold_of = {s: k % folds for k, s in enumerate(stills)}
    result = []
    for k in range(folds):
        fit = [r for r in train if fold_of[(r["scene"], r["still"])] != k]
        held = [r for r in train if fold_of[(r["scene"], r["still"])] == k]
        view = out / "views" / f"fold{k}"
        link_view(view, fit, val)
        model = YOLO(str(BASE))
        model.train(data=str(view), project=str(out / "models"), name=f"fold{k}", exist_ok=True, seed=k + 1, **TRAIN)
        best = YOLO(str(out / "models" / f"fold{k}" / "weights" / "best.pt"))
        p = probs(best, [r["path"] for r in held])
        for r, pr in zip(held, p):
            result.append({"file": r["file"], "path": r["path"], "label": r["label"], "fold": k, "role": r["role"],
                           "heading": r["heading_to_camera_deg"], **{f"p_{c}": round(float(v), 4) for c, v in zip(CLASSES, pr)}})
        print("FOLD", k, len(held), flush=True)
    with open(out / "oof.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(result[0]))
        w.writeheader()
        w.writerows(result)


def confident_learning(labels, p):
    """Confident learning (Northcutt et al.), the confident-joint off-diagonal rule, for when cleanlab is not installed:
    each class's threshold is the mean out-of-fold probability of that class over the crops labelled with it; a crop's
    confident label is the most probable class whose probability reaches its threshold; a crop whose confident label
    differs from its given label is flagged. Ranked by self-confidence (the probability of the given label), lowest first."""
    k = p.shape[1]
    thr = np.array([p[labels == j, j].mean() if (labels == j).any() else 1.0 for j in range(k)])
    over = p >= thr[None, :]
    conf = np.where(over.any(1), np.argmax(np.where(over, p, -1.0), 1), labels)
    flagged = np.flatnonzero(conf != labels)
    return flagged[np.argsort(p[flagged, labels[flagged]])], thr


def cleanlab_check(out):
    rows = list(csv.DictReader(open(out / "oof.csv")))
    p = np.array([[float(r[f"p_{c}"]) for c in CLASSES] for r in rows])
    labels = np.array([CLASSES.index(r["label"]) for r in rows])
    try:
        from cleanlab.filter import find_label_issues
        issues, method = find_label_issues(labels, p, return_indices_ranked_by="self_confidence"), "cleanlab find_label_issues"
        thr = None
    except ImportError:
        issues, thr = confident_learning(labels, p)
        method = "confident learning, confident-joint off-diagonals (implemented here; cleanlab is not installed)"
    flagged = [rows[i] for i in issues]
    res = {"method": method, "class thresholds": None if thr is None else {c: round(float(v), 3) for c, v in zip(CLASSES, thr)},
           "crops": len(rows), "flagged": len(flagged), "share": round(len(flagged) / len(rows), 4),
           "spec point 9 (under 1%)": "pass" if len(flagged) / len(rows) < 0.01 else "fail",
           "out-of-fold top-label accuracy": round(float((p.argmax(1) == labels).mean()), 3),
           "flagged by given label -> top out-of-fold label": dict(Counter(f"{r['label']} -> {CLASSES[int(np.argmax([float(r[f'p_{c}']) for c in CLASSES]))]}" for r in flagged)),
           "flagged by role": dict(Counter(r["role"] for r in flagged)),
           "worst": [{k: r[k] for k in ("file", "label", "role", "heading", "p_cant_tell", "p_not_target", "p_target")} for r in flagged[:48]]}
    (out / "cleanlab.json").write_text(json.dumps(res, indent=1))
    from PIL import Image, ImageDraw
    tiles = []
    for r in flagged[:48]:
        im = Image.open(r["path"]).convert("RGB").resize((128, 128))
        d = ImageDraw.Draw(im)
        top = CLASSES[int(np.argmax([float(r[f"p_{c}"]) for c in CLASSES]))]
        d.rectangle([0, 0, 128, 22], fill=(0, 0, 0))
        d.text((2, 1), f"{r['label'][:8]}>{top[:8]}", fill=(255, 255, 0))
        d.text((2, 11), f"{r['role'][:10]} {float(r['heading']):.0f}", fill=(255, 255, 255))
        tiles.append(im)
    if tiles:
        sheet = Image.new("RGB", (128 * 8, 128 * ((len(tiles) + 7) // 8)))
        for k, im in enumerate(tiles):
            sheet.paste(im, ((k % 8) * 128, (k // 8) * 128))
        sheet.save(out / "cleanlab_worst.jpg", quality=90)
    print(json.dumps({k: v for k, v in res.items() if k != "worst"}, indent=1))


def curve(batch, out, fractions, seeds):
    from ultralytics import YOLO
    rows = rows_of(batch)
    train = [r for r in rows if r["split"] == "train"]
    val = [r for r in rows if r["split"] == "val"]
    test = [r for r in rows if r["split"] == "test"]
    stills = sorted({(r["scene"], r["still"]) for r in train})
    random.Random(0).shuffle(stills)
    lab = np.array([CLASSES.index(r["label"]) for r in test])
    back = np.array([abs(float(r["heading_to_camera_deg"])) >= 120 for r in test])
    tgt = np.array([r["target"] == "True" for r in test])
    res = []
    for frac in fractions:
        keep = set(stills[:max(1, int(round(frac * len(stills))))])
        fit = [r for r in train if (r["scene"], r["still"]) in keep]
        for seed in seeds:
            view = out / "views" / f"f{frac}_s{seed}"
            counts = link_view(view, fit, val)
            model = YOLO(str(BASE))
            model.train(data=str(view), project=str(out / "models"), name=f"f{frac}_s{seed}", exist_ok=True, seed=seed, **TRAIN)
            best = YOLO(str(out / "models" / f"f{frac}_s{seed}" / "weights" / "best.pt"))
            p = probs(best, [r["path"] for r in test])
            top = p.argmax(1)
            row = {"fraction": frac, "seed": seed, "train stills": len(keep), "train crops": len(fit), "after balancing": counts,
                   "test top-label accuracy": round(float((top == lab).mean()), 3),
                   "test targets top label target": round(float((top[lab == 2] == 2).mean()), 3),
                   "test not-target and can't-tell called target (top label)": round(float((top[lab != 2] == 2).mean()), 3),
                   "test target backs called not target": int(((top == 1) & tgt & back).sum())}
            res.append(row)
            print("CURVE", json.dumps(row), flush=True)
    (out / "curve.json").write_text(json.dumps(res, indent=1))


def main():
    args = sys.argv[1:]
    mode = args[0]
    opt = {}
    for key in ("--folds", "--fractions", "--seeds"):
        if key in args:
            k = args.index(key)
            opt[key], args = args[k + 1], args[:k] + args[k + 2:]
    if mode == "nearcopy":
        nearcopy(Path(args[1]), Path(args[2]))
    elif mode == "kfold":
        kfold(Path(args[1]), Path(args[2]), int(opt.get("--folds", 5)))
    elif mode == "cleanlab":
        cleanlab_check(Path(args[1]))
    elif mode == "curve":
        curve(Path(args[1]), Path(args[2]), [float(v) for v in opt.get("--fractions", "0.25,0.5,1.0").split(",")],
              [int(v) for v in opt.get("--seeds", "1,2").split(",")])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
