"""How far are rendered crops from real ones? (training test T9, wiki plan page training-tests)   python -I tools/audit/render_gap.py [--n 400]

Every crop is turned into the 256 numbers the general pretrained classifier (yolo11n-cls, ImageNet; not the shirt model) gives for it.
Two numbers then say how far a set of rendered crops is from the real crops of the wearer:
  distance   the Frechet distance between the two clouds of numbers (as FID does), in a 32-number summary fitted on all sets together
  told apart how often a crop's 5 nearest neighbours mostly come from its own side, rendered or real, with as many of each (50% = cannot
             be told apart, 100% = always). Nothing is trained: real crops are read and compared, never used to train any model.
Sets: rendered wearer crops of versions 3.2 and 3.6 as they are, and version 3.2's through each step of view_steps.py (T7, T8). A step
that brings the rendered crops nearer the real ones lowers both numbers. Changed in the plan from "a small model trained to tell them
apart": the project keeps real footage out of every training, so this uses a fixed model and neighbours instead."""
import argparse
import glob
import sys
from pathlib import Path

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "sim/shirt_render"))
import view_steps  # noqa: E402

a = argparse.ArgumentParser()
a.add_argument("--n", type=int, default=400)
a.add_argument("--seed", type=int, default=1)
a.add_argument("--band", default="", help="lo,hi: only crops whose side is lo to hi px, real and rendered alike, so that size and the blur of enlarging do not decide")
args = a.parse_args()
rng = np.random.default_rng(args.seed)
SR = REPO / "sim/shirt_render/synthetic_data"
REAL = sorted(glob.glob(str(REPO / "sources/downloads/real_2026-12-12/crops/test/target/*.jpg")))
V32 = sorted(glob.glob(str(SR / "v3.2_2026-12-08_camera_grid/batches/a/crops/train/target/*.jpg")))
V36 = sorted(glob.glob(str(SR / "v3.6.2_2026-12-16_one_job_a_still/batches/first/crops/train/target/*.jpg")))
V37 = sorted(glob.glob(str(SR / "v3.7_2026-12-18_every_side_and_follow/batches/first/crops/train/target/*.jpg")))
if args.band:
    lo, hi = map(int, args.band.split(","))
    size = lambda f: max(cv2.imread(f).shape[:2])  # noqa: E731
    REAL, V32, V36, V37 = ([f for f in L if lo <= size(f) <= hi] for L in (REAL, V32, V36, V37))
CLOTH = {"step": "cloth", "share": 1.0, "gain": [1.2, 1.9], "shade": [1.0, 1.2]}
DARK = {"step": "dark", "share": 0.3, "gain": [0.6, 0.9]}
CAM = {"step": "camera", "share": 0.5, "gain": [1, 8]}


def pick(files, n):
    return [files[i] for i in sorted(rng.choice(len(files), min(n, len(files)), replace=False))]


def pictures(files, steps=None):
    out = []
    for f in files:
        im = cv2.imread(f)
        if steps:
            new = view_steps.change(im, Path(f).name, steps)
            im = im if new is None else new
        out.append(im)
    return out


def features(ims):
    from ultralytics import YOLO
    m = YOLO(str(REPO / "sources/downloads/yolo/yolo11n-cls.pt"))
    out = []
    for i in range(0, len(ims), 64):
        out += [e.cpu().numpy() for e in m.embed(ims[i:i + 64], imgsz=192, device="cpu", verbose=False)]
    return np.array(out)


def frechet(a, b):
    from scipy import linalg
    ma, mb = a.mean(0), b.mean(0)
    ca, cb = np.cov(a, rowvar=False), np.cov(b, rowvar=False)
    s = linalg.sqrtm(ca @ cb)
    return float(((ma - mb) ** 2).sum() + np.trace(ca + cb - 2 * np.real(s)))


def told_apart(a, b, k=5):
    n = min(len(a), len(b)); x = np.vstack([a[:n], b[:n]]); side = np.r_[np.zeros(n), np.ones(n)]
    x = (x - x.mean(0)) / (x.std(0) + 1e-9)
    d = ((x[:, None, :] - x[None, :, :]) ** 2).sum(-1); np.fill_diagonal(d, np.inf)
    nn = np.argsort(d, 1)[:, :k]
    return float(((side[nn].mean(1) > 0.5) == side).mean())


n = min(args.n, len(REAL) // 2, len(V32), len(V36), len(V37))           # half the real crops are kept back for the floor
real_files = pick(REAL, n)
v32 = pick(V32, n)
sets = {"real, the wearer (2026-12-12)": pictures(real_files),
        "rendered 3.2 as it is": pictures(v32),
        "rendered 3.6 as it is": pictures(pick(V36, n)),
        "3.2, cloth brightened (T7)": pictures(v32, [CLOTH]),
        "3.2, a third darkened (T7)": pictures(v32, [DARK]),
        "3.2, both (T7)": pictures(v32, [CLOTH, DARK]),
        "3.2, camera look on half (T8)": pictures(v32, [CAM]),
        "3.2, all three": pictures(v32, [CLOTH, DARK, CAM])}
F = {k: features(v) for k, v in sets.items()}
# a second draw of real crops: how far real is from real, the floor of both numbers
rest = [f for f in REAL if f not in set(real_files)]
F["real, another draw (the floor)"] = features(pictures(pick(rest, n)))
F["rendered 3.7 as it is"] = features(pictures(pick(V37, n)))          # drawn last, so that the other sets are the same crops as before
allf = np.vstack(list(F.values())); mu = allf.mean(0); u, s, vt = np.linalg.svd(allf - mu, full_matrices=False)
P = {k: (v - mu) @ vt[:32].T for k, v in F.items()}
real = P["real, the wearer (2026-12-12)"]
print(f"size band: {args.band or 'all'}");print(f"{'crops of the wearer, against the real ones':42s} {'distance':>9s} {'told apart':>11s}   n")
for k, v in P.items():
    if k.startswith("real, the wearer"):
        continue
    print(f"{k:42s} {frechet(real, v):9.2f} {100 * told_apart(real, v):10.0f}%   {len(v)}")
