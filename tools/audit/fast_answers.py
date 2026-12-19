"""compare_versions.py's answers, quicker: each crop is opened and resized once, eight at a time, and kept for every run of a model; the card
does the rest. The resizing is the library's own (the model's predictor.transforms), so only the card's rounding differs.
    python tools/audit/fast_answers.py check NAME       against the answers already saved: largest difference, and the scores both ways"""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

KEPT = {}


def pictures(paths, imgsz, transforms):
    """crops x 3 x size x size, 0 to 1, as the library's classify predictor makes them"""
    import torch
    from PIL import Image

    def one(p):
        return (transforms(Image.fromarray(cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB))) * 255).round().to(torch.uint8)
    key = (imgsz, tuple(map(str, paths)))
    if key not in KEPT:
        # ANSWER_THREADS (2026-12-19): beside flights the eight loaders and the library's own threads took 24 threads of the processor
        # while the guard knew of 2. With it set, that many loaders and one thread each
        n = int(os.environ.get("ANSWER_THREADS", "0"))
        if n:
            torch.set_num_threads(1)
            cv2.setNumThreads(1)
        with ThreadPoolExecutor(n or 8) as ex:
            KEPT[key] = torch.stack(list(ex.map(one, paths))) if paths else torch.zeros((0, 3, imgsz, imgsz), dtype=torch.uint8)
    return KEPT[key]


def target_answers(weights, imgsz, sets, device="cuda:0"):
    """{set: p(target)} for one run; sets: {set: paths}"""
    import torch
    from ultralytics import YOLO
    m = YOLO(str(weights))
    m.predict(np.zeros((64, 64, 3), np.uint8), imgsz=imgsz, device=device, verbose=False)        # sets up the predictor and its transforms
    net, target = m.predictor.model, next(i for i, n in m.names.items() if n == "target")
    out = {}
    with torch.inference_mode():
        for k, ps in sets.items():
            x, p = pictures(ps, imgsz, m.predictor.transforms), []
            for i in range(0, len(x), 256):
                y = net(x[i:i + 256].to(device, dtype=torch.float32) / 255)
                y = y[0] if isinstance(y, (list, tuple)) else y
                p.append(y[:, target].cpu().numpy())
            out[k] = np.concatenate(p).astype(float) if p else np.zeros(0)
    return out


def check(name):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import compare_versions as cv
    sets = {k: cv.crops(v) for k, v in cv.all_sets().items()}
    worst, flips, shares = 0., 0, []
    for seed, weights, imgsz, _ in cv.models(name) if hasattr(cv, "models") else __import__("scoreboard").models(name):
        t = time.time()
        new, old = target_answers(weights, imgsz, {k: v[0] for k, v in sets.items()}), np.load(__import__("scoreboard").OUT / name / f"answers_seed{seed}.npz")
        s = time.time() - t
        for k, (_, kind, _) in sets.items():
            worst, flips = max(worst, float(np.abs(new[k] - old[k]).max())), flips + int(((new[k] > .5) != (old[k] > .5)).sum())
            w, o, one = np.where(kind == 1)[0], np.where(kind == 0)[0], np.ones(len(kind))
            if len(w) and len(o):
                shares.append((k, cv.found_at(old[k], one, w, o, .02), cv.found_at(new[k], one, w, o, .02)))
        print(f"run {seed}: {sum(len(v[0]) for v in sets.values())} crops in {s:.1f} s", flush=True)
    print(f"largest difference {worst:.4f}; answers on the other side of 0.5: {flips}")
    for k in sets:
        a = [(x, y) for n, x, y in shares if n == k]
        if a:
            print(f"  {k}: found at 2%: saved {100 * np.mean([x for x, _ in a]):.2f}%, here {100 * np.mean([y for _, y in a]):.2f}%; largest change of one run {100 * max(abs(x - y) for x, y in a):.2f} points")


if __name__ == "__main__":
    check(sys.argv[2])
