"""One scoreboard over several seeds (vision track step 1): train a classifier recipe with five seeds and score every
seed the same way, so a change counts only if it beats the spread between seeds.

    python -I tools/audit/scoreboard.py train RECIPE [--seeds 1,2,3,4,5] [--imgsz 128]
    python -I tools/audit/scoreboard.py score NAME [NAME ...]          (NAME = <recipe>_<imgsz>, or "v31_baseline")
    python -I tools/audit/scoreboard.py video NAME [--sizes 1280,416]   (video test runs for every seed, then replays)

Scores, on simulated data held out from training (no step waits on new footage):
  - the version 3.1 test split (test-only scenes and held-out skies; the same crops for every model, so models trained on
    different data versions meet the same test), and the version 3.2 test split when it exists;
  - by view of the target, by look-alike kind, and the safety number (not-target and can't-tell crops called target);
  - the 2026-12-03 phone crops as a reference line only;
  - the real crops labelled by what they show (pools REAL_POOLS, problem D14), test only: reported, never used to pick
    a threshold or a rule. `score` does it with the rest; `real NAME ...` does it alone.
The video test (video_eval.py at the given detector sizes) is replayed with the node's per-frame rule and with the
per-second rule of finding 44 (lock_search.replay), so the lock decides with the classifier's answers.
Threshold for each model: picked on its own recipe's val split (pool labels), as train_classifier.py does.
Writes sim/shirt_render/runs/audit/scoreboard/<NAME>/ (git-ignored) and scoreboard.json there.
"""
import csv
import json
import os
import re
import statistics
import subprocess
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
OUT = SR / "runs" / "audit" / "scoreboard"
sys.path[:0] = [str(Path(__file__).resolve().parent), str(SR)]
BASE = REPO / "sources" / "downloads" / "yolo" / "yolo11n-cls.pt"
REAL = REPO / "sources" / "downloads" / "target_shirt_2026-12-03"
SPLITS = {"v3.1 test": SR / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "batches" / "a" / "crops",
          "v3.2 test": SR / "synthetic_data" / "v3.2_2026-12-08_camera_grid" / "batches" / "a" / "crops",
          # version 3.3 test crops, scored when the batch has been prepared (new poses, worn things, test street and woodland)
          "v3.3 pilot test": SR / "synthetic_data" / "v3.3_2026-12-09_people_states" / "batches" / "pilot1" / "crops",
          "v3.3 test": SR / "synthetic_data" / "v3.3_2026-12-09_people_states" / "batches" / "a" / "crops",
          "v3.6 pilot test": SR / "synthetic_data" / "v3.6_2026-12-15_real_look_and_cover" / "batches" / "pilot1" / "crops",
          "v3.6 near test": SR / "synthetic_data" / "v3.6_2026-12-15_real_look_and_cover" / "batches" / "neartest1" / "crops"}
LOOKALIKES = ("blue_long_exact", "blue_long", "navy_long", "blue_short", "print_long", "color")
TRAIN = dict(epochs=25, patience=8, batch=256, device=0, workers=4, pretrained=True, amp=False, plots=False,
             hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5, degrees=5.0, verbose=False)

REAL_POOLS = {"real 12-12": REPO / "sources" / "downloads" / "real_2026-12-12" / "crops",
              "real 12-03": REPO / "sources" / "downloads" / "real_2026-12-03_evidence3" / "crops"}


def models(name):
    """(seed, weights, imgsz, val crops dir) for a scoreboard entry."""
    if name == "v31_baseline":         # the five 128 px seeds of the audit (classifier_rescore.py train)
        return [(s, SR / "runs" / "audit" / f"seed{s}" / "weights" / "best.pt", 128, SPLITS["v3.1 test"]) for s in range(1, 6)]
    rec = json.loads((OUT / name / "entry.json").read_text())
    return [(s, OUT / name / f"seed{s}" / "weights" / "best.pt", rec["imgsz"], Path(rec["val_crops"])) for s in rec["seeds"]]


def train(recipe_path, seeds, imgsz):
    from ultralytics import YOLO
    from pools import build
    from train_classifier import balance
    recipe = json.loads(Path(recipe_path).read_text())
    view = build(recipe_path)
    counts = balance(view / "train")
    name = f"{recipe['name']}_{imgsz}"
    if os.environ.get("SCOREBOARD_DRY_RUN"):      # tools/chain_dry_run.sh: one short epoch under a name of its own
        name += "_dryrun"
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    val_pool = recipe["val"][0]
    reg = json.loads((SR / "data_pools.json").read_text())
    val_crops = SR / reg["pools"][val_pool["pool"]]["path"] / "batches" / val_pool["batches"][0] / "crops"
    (out / "entry.json").write_text(json.dumps({"recipe": recipe["name"], "imgsz": imgsz, "seeds": seeds, "after balancing": counts,
                                                "val_crops": str(val_crops),
                                                "train_overrides": recipe.get("train_overrides", {})}, indent=1))
    # each run in a process of its own: in one process the data workers of the finished runs stayed (0.7 GB each, 20 GB by the fifth run)
    # and held up the simulator, which waits for free memory (2026-12-16)
    only = os.environ.get("SCOREBOARD_SEED")
    if only is None and len(seeds) > 1:
        for s in seeds:
            # Windows ends a process now and then with a fault of its own (0xC0000005 and the like; problem S9), on 2026-12-18 just after a run was
            # finished and saved. Such a run is started again: a finished one is kept, an unfinished one begins anew. Any other error still stops all
            for left in (3, 2, 1, 0):
                code = subprocess.run([sys.executable, "-I", *sys.argv], env=dict(os.environ, SCOREBOARD_SEED=str(s))).returncode
                if code == 0:
                    break
                if code & 0xFFFFFFFF < 0xC0000000 or not left:
                    sys.exit(f"{name} run {s}: ended with code {code & 0xFFFFFFFF:#x}")
                print(f"RUN {s} CRASHED ({code & 0xFFFFFFFF:#x}), started again", flush=True)
        return
    for s in seeds if only is None else [int(only)]:
        # a run that was finished before the job was started again (tools/run_watched.py) is not done twice; trained with the same list
        done, same = out / f"seed{s}" / "finished.json", {"counts": counts, "recipe": recipe, "imgsz": imgsz}
        if done.exists() and json.loads(done.read_text()) == json.loads(json.dumps(same)):
            print("ALREADY TRAINED", name, s, flush=True)
            continue
        start = str(BASE)
        if recipe.get("first_stage"):
            # two steps (training-tests T3b, 2026-12-17): first only what the recipe's "first_stage" names (the last layer, the rest
            # held), then the main training from there
            YOLO(start).train(data=str(view), imgsz=imgsz, project=str(out), name=f"seed{s}_first", exist_ok=True, seed=s,
                              **{**TRAIN, **recipe["first_stage"], **({"epochs": 1} if os.environ.get("SCOREBOARD_DRY_RUN") else {})})
            start = str(out / f"seed{s}_first" / "weights" / "last.pt")
        # a recipe may change training settings by name ("train_overrides", e.g. {"hsv_h": 0.03} for candidate C14)
        # "keep_last_epochs": N in a recipe (problem D19, 2026-12-19): the run trains to its last epoch (no early stop) and the model kept
        # is its last N epochs averaged, not the best epoch by validation. Without it nothing changes
        keep = recipe.get("keep_last_epochs")
        args = {**TRAIN, **recipe.get("train_overrides", {}), **({"epochs": 1} if os.environ.get("SCOREBOARD_DRY_RUN") else {})}
        if keep:
            args.update(patience=args["epochs"], save_period=1)
        YOLO(start).train(data=str(view), imgsz=imgsz, project=str(out), name=f"seed{s}", exist_ok=True, seed=s, **args)
        if keep:
            average_last(out / f"seed{s}" / "weights", keep)
        done.write_text(json.dumps(same))
        print("TRAINED", name, s, flush=True)


def average_last(weights, n):
    """A run's last n epochs averaged into best.pt (the weights the trainer smooths as it goes); the trainer's own choice, the best epoch
    by validation, stays as best_by_validation.pt. Why: inside one run the score on real photos moves by 5 points and more from one epoch
    to the next while validation is level, so the epoch kept by validation is a draw; runs trained to the end and averaged over their
    last 4 epochs lie sd 1.8 apart on the real photos, runs kept by validation sd 7.5 (problem D19)."""
    import torch
    ep = sorted(weights.glob("epoch*.pt"), key=lambda p: int(re.search(r"epoch(\d+)", p.name)[1]))
    if len(ep) < n:
        sys.exit(f"{weights}: {len(ep)} epochs saved, {n} wanted")
    cks = [torch.load(p, map_location="cpu", weights_only=False) for p in ep[-n:]]
    ms = [(c.get("ema") or c["model"]).float() for c in cks]
    sd = [m.state_dict() for m in ms]
    with torch.no_grad():
        ms[0].load_state_dict({k: (torch.stack([s[k] for s in sd]).mean(0) if sd[0][k].is_floating_point() else sd[0][k]) for k in sd[0]})
    cks[0]["model"], cks[0]["ema"] = ms[0].half(), None
    (weights / "best.pt").replace(weights / "best_by_validation.pt")
    torch.save(cks[0], weights / "best.pt")
    for p in ep[:-n]:
        p.unlink()


def probs(model, paths, imgsz):
    out, names = [], None
    for k in range(0, len(paths), 256):
        for r in model.predict([str(p) for p in paths[k:k + 256]], imgsz=imgsz, device=0, verbose=False):
            names = r.names
            out.append(r.probs.data.cpu().numpy())
    idx = {v: k for k, v in names.items()}
    p = np.array(out)
    return p[:, idx["target"]], p[:, idx["not_target"]], p[:, idx["cant_tell"]]


def threshold(model, val_crops, imgsz):
    t, _, _ = probs(model, sorted((val_crops / "val" / "target").glob("*.jpg")), imgsz)
    o, _, _ = probs(model, sorted((val_crops / "val" / "not_target").glob("*.jpg")), imgsz)
    grid = np.linspace(0.01, 0.99, 99)
    return float(max(grid, key=lambda x: (t >= x).mean() + (o < x).mean()))


def split_scores(model, crops, imgsz, thr):
    rows = [r for r in csv.DictReader(open(crops / "index.csv")) if r["file"] and r["split"] == "test"]
    if not rows:
        return None
    pt, pn, pc = probs(model, [crops / "test" / r["label"] / r["file"] for r in rows], imgsz)
    lab = np.array([r["label"] for r in rows])
    top = np.array(["target", "not_target", "cant_tell"])[np.argmax(np.c_[pt, pn, pc], 1)]
    acc = pt >= thr
    head = np.array([abs(float(r["heading_to_camera_deg"])) for r in rows])
    is_t = np.array([r["target"] == "True" for r in rows])
    role = np.array([r["role"] for r in rows])
    view = np.where(head < 60, "front", np.where(head < 120, "side", "back"))
    res = {"crops": len(rows), "top-label accuracy": round(float((top == lab).mean()), 3),
           "targets found": round(float(acc[lab == "target"].mean()), 3),
           "safety: not-target and can't-tell called target": round(float(acc[lab != "target"].mean()), 3),
           "can't tell called target": round(float(acc[lab == "cant_tell"].mean()), 3) if (lab == "cant_tell").any() else None}
    for v in ("front", "side", "back"):
        k = is_t & (view == v)
        res[f"target {v}: accepted / called not target"] = [int(k.sum()), round(float(acc[k].mean()), 3), int((top[k] == "not_target").sum())] if k.any() else None
    if "state" in rows[0]:                # version 3.3 on: targets found by body state and by what is worn
        state = np.array([r.get("state", "") for r in rows])
        worn = np.array([r.get("worn", "") for r in rows])
        for s_name in ("crouch", "bend", "sit", "kneel"):
            k = (lab == "target") & (state == s_name)
            if k.any():
                res[f"targets found, {s_name}"] = [int(k.sum()), round(float(acc[k].mean()), 3)]
        for w_name, k in (("nothing worn", (lab == "target") & (worn == "")), ("something worn", (lab == "target") & (worn != ""))):
            if k.any():
                res[f"targets found, {w_name}"] = [int(k.sum()), round(float(acc[k].mean()), 3)]
    for r in LOOKALIKES:
        k = (role == r) & ~is_t & (lab == "not_target")
        if k.any():
            res[f"look-alike {r} accepted"] = [int(k.sum()), round(float(acc[k].mean()), 3)]
    return res


def reference(model, imgsz, thr):
    rows = sorted((r for r in csv.DictReader(open(REAL / "labels" / "index.csv")) if r["status"] == "target" and r["shirt_in_box"] == "1"),
                  key=lambda r: r["crop"])
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(REAL / "views.csv"))}
    pt, _, _ = probs(model, [REAL / "labels" / "crops" / "target" / r["crop"] for r in rows], imgsz)
    v = np.array([views.get(r["crop"], "?") for r in rows])
    acc = pt >= thr
    return {"all": round(float(acc.mean()), 3), **{x: round(float(acc[v == x].mean()), 3) for x in ("front", "side", "back")}}


def real_scores(model, imgsz, thr):
    """The real crops by label, and the groups rows 7 to 9 of version 3.6 aim at."""
    res = {}
    for name, crops in REAL_POOLS.items():
        if not (crops / "index.csv").exists():
            continue
        rows = [r for r in csv.DictReader(open(crops / "index.csv", encoding="utf-8")) if r["file"] and r["label"] in ("target", "not_target", "cant_tell")]
        pt, pn, pc = probs(model, [crops / r["split"] / r["label"] / r["file"] for r in rows], imgsz)
        lab, acc = np.array([r["label"] for r in rows]), pt >= thr
        top = np.array(["target", "not_target", "cant_tell"])[np.argmax(np.c_[pt, pn, pc], 1)]
        hidden, over = np.array([r["hidden_by_object"] == "1" for r in rows]), np.array([float(r.get("overlap") or 0) for r in rows])
        tgt, other = lab == "target", lab == "not_target"
        groups = {"top-label accuracy": (lab == lab, top == lab), "targets found": (tgt, acc), "not-target called target": (other, acc),
                  "can't tell called target": (lab == "cant_tell", acc), "targets found, hidden by a thing": (tgt & hidden, acc),
                  "targets found, another person over 20% of the box": (tgt & (over > 0.2), acc),
                  "not-target called target, sharing the box": (other & (over > 0.2), acc)}
        res[name] = {k: [int(m.sum()), round(float(v[m].mean()), 3)] for k, (m, v) in groups.items() if m.any()}
    return res


def print_real(names, board):
    for pool in REAL_POOLS:
        keys = next((list(b["real"][pool]) for n in names for b in board[n].values() if pool in b.get("real", {})), [])
        for k in keys:
            got = {n: [b["real"][pool][k] for b in board[n].values() if pool in b.get("real", {})] for n in names}
            count = next(v[0][0] for v in got.values() if v)
            print(f"{f'{pool} (test only): {k} [{count}]':72s} " + " ".join(f"{fmt([x[1] for x in got[n]]):>28s}" for n in names))


def real(names):
    from ultralytics import YOLO
    board = {}
    for name in names:
        board[name] = {}
        for s, w, imgsz, val in models(name):
            if w.exists():
                m = YOLO(str(w))
                thr = threshold(m, val, imgsz)
                board[name][s] = {"threshold": round(thr, 2), "real": real_scores(m, imgsz, thr)}
        (OUT / name / "real.json").write_text(json.dumps(board[name], indent=1))
    print(f"{'real crops (mean over seeds, lowest-highest)':72s} " + " ".join(f"{n:>28s}" for n in names))
    print_real(names, board)


def score(names):
    from ultralytics import YOLO
    board = {}
    for name in names:
        board[name] = {}
        for s, w, imgsz, val in models(name):
            if not w.exists():
                continue
            m = YOLO(str(w))
            thr = threshold(m, val, imgsz)
            board[name][s] = {"threshold": round(thr, 2), **{k: split_scores(m, c, imgsz, thr) for k, c in SPLITS.items() if (c / "index.csv").exists()},
                              "reference clips (reference only)": reference(m, imgsz, thr), "real": real_scores(m, imgsz, thr)}
        (OUT / name).mkdir(parents=True, exist_ok=True)
        (OUT / name / "scoreboard.json").write_text(json.dumps(board[name], indent=1))
    rows = []
    for split in SPLITS:
        rows += [(split, k) for k in ("top-label accuracy", "targets found", "safety: not-target and can't-tell called target", "can't tell called target")]
        rows += [(split, f"target {v}: accepted / called not target") for v in ("front", "side", "back")]
        rows += [(split, f"look-alike {r} accepted") for r in LOOKALIKES]
    print(f"{'measure (mean over seeds, lowest-highest)':72s} " + " ".join(f"{n:>28s}" for n in names))
    print(f"{'threshold':72s} " + " ".join(f"{fmt([b['threshold'] for b in board[n].values()]):>28s}" for n in names))
    for split, key in rows:
        cells = []
        for n in names:
            vals = []
            for b in board[n].values():
                x = (b.get(split) or {}).get(key)
                if x is None:
                    continue
                vals.append(x[1] if isinstance(x, list) and len(x) >= 2 and key.startswith(("target", "look")) else x)
                if key.startswith("target") and isinstance(x, list):
                    vals[-1] = x[1]
            cells.append(fmt(vals))
        if any(c != "-" for c in cells):
            print(f"{split + ': ' + key:72s} " + " ".join(f"{c:>28s}" for c in cells))
        if key.startswith("target ") and key.endswith("not target"):
            cells = [fmt([(b.get(split) or {}).get(key, [0, 0, 0])[2] for b in board[n].values() if (b.get(split) or {}).get(key)], "{:.0f}") for n in names]
            if any(c != "-" for c in cells):
                print(f"{split + ': ' + key.replace('accepted / ', '') + ' (count)':72s} " + " ".join(f"{c:>28s}" for c in cells))
    for k in ("all", "front", "side", "back"):
        print(f"{'reference clips (reference only): ' + k:72s} " + " ".join(f"{fmt([b['reference clips (reference only)'][k] for b in board[n].values()]):>28s}" for n in names))
    print_real(names, board)


def fmt(vals, f="{:.3f}"):
    vals = [v for v in vals if v is not None]
    if not vals:
        return "-"
    return f"{f.format(statistics.mean(vals))} ({f.format(min(vals))}-{f.format(max(vals))})"


def video(name, sizes):
    folder = OUT / name / "video"
    folder.mkdir(parents=True, exist_ok=True)
    for s, w, imgsz, _ in models(name):
        for det in sizes:
            out = folder / f"seed{s}_det{det}"
            if (out / "summary.json").exists():
                continue
            cmd = [sys.executable, "video_eval.py", str(w), "synthetic_data/videotest_v1_2026-12-05_first_set", str(out),
                   "--imgsz", str(det), "--cls-imgsz", str(imgsz)]
            print("VIDEO", name, s, det, flush=True)
            with open(str(out) + ".log", "w") as log:
                subprocess.run(cmd, cwd=SR, stdout=log, stderr=subprocess.STDOUT)
    from lock_search import NODE, load, score as replay_score, summary
    per_second = dict(NODE, per_second=True, rate=4.0, cap=20.0, clip_neg=1.5, drop=-6.0)
    runs = load([str(folder.relative_to(SR / "runs"))])
    res = {}
    for label, rule in (("node per-frame rule", NODE), ("per-second rule (finding 44)", per_second)):
        rows = replay_score(runs, rule)
        res[label] = {"summary": summary(rows), "runs": rows}
        print(label, json.dumps(summary(rows)))
    (OUT / name / "video_scores.json").write_text(json.dumps(res, indent=1))


def main():
    args = sys.argv[1:]
    mode = args[0]
    opt = {}
    for key in ("--seeds", "--imgsz", "--sizes"):
        if key in args:
            k = args.index(key)
            opt[key], args = args[k + 1], args[:k] + args[k + 2:]
    if mode == "train":
        train(args[1], [int(x) for x in opt.get("--seeds", "1,2,3,4,5").split(",")], int(opt.get("--imgsz", 128)))
    elif mode == "score":
        score(args[1:])
    elif mode == "real":
        real(args[1:])
    elif mode == "video":
        video(args[1], [int(x) for x in opt.get("--sizes", "1280,416").split(",")])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
