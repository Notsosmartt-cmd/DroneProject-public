"""The tests scored a second time through the drone camera's look (training test T8, wiki plan page training-tests; problem D13).
    python -I tools/audit/score_through_look.py MODEL_192 [MODEL_192 ...] [--device 0]

The fixed rendered tests (sim/shirt_render/compare_rules.json) and the real crops of 2026-12-12 are put through tools/camera_look.py once
(gain drawn 1 to 8 per crop, from a hash of its name) into sim/shirt_render/runs/audit/look_tests/ (not in git; made again if missing),
then each model's runs are scored on them the same way as tools/audit/variants_table.py: the wearer's crops found when 2% of the others'
are let through, single runs averaged, beside the same model on the tests as they are. The real crops are a phone's, sharper than the
drone camera's to begin with; through the look they are a rough stand-in for the drone's pictures, not a measurement of them.
Nothing is trained, no pool is written: the copies are of test splits, made for scoring only."""
import csv
import shutil
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import compare_versions as cv  # noqa: E402
from camera_look import look  # noqa: E402

LOOK = cv.REPO / "sim/shirt_render/runs/audit/look_tests"
SETS = {**cv.RULES["fixed_tests"], "real 12-12": cv.RULES["real_tests"]["real 12-12"]}


def through(name, folder):
    """The test split of `folder` through the camera's look, with the same index, in LOOK/name; made once."""
    out = LOOK / name.replace(" ", "_")
    if (out / "done").exists():
        return out
    shutil.rmtree(out, ignore_errors=True)
    paths, kind, _ = cv.crops(folder)
    src = cv.REPO / folder
    for p in paths:
        dst = out / p.relative_to(src)
        dst.parent.mkdir(parents=True, exist_ok=True)
        g = float(np.exp(np.random.default_rng(zlib.crc32(p.name.encode())).uniform(0, np.log(8))))
        cv2.imwrite(str(dst), look(cv2.imread(str(p)), gain=g, seed=zlib.crc32(p.name.encode())), [cv2.IMWRITE_JPEG_QUALITY, 95])
    shutil.copy(src / "index.csv", out / "index.csv")
    (out / "done").write_text("made from " + str(folder))
    return out


def found(p, kind, rate=0.02):
    o = np.sort(p[kind == 0])[::-1]
    return float((p[kind == 1] > o[int(rate * len(o))]).mean())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    device = sys.argv[sys.argv.index("--device") + 1] if "--device" in sys.argv else "0"
    args = [a for a in args if a != device]
    from scoreboard import models
    from ultralytics import YOLO
    looked = {k: through(k, v) for k, v in SETS.items()}
    print(f"{'model':30s} " + " ".join(f"{k + (' as is' if i == 0 else ' look'):>18s}" for k in SETS for i in (0, 1)))
    for name in args:
        runs = [(w, imgsz) for _, w, imgsz, _ in models(name) if w.exists()]
        row = []
        for k, folder in SETS.items():
            paths, kind, _ = cv.crops(folder)
            lpaths = [looked[k] / Path(p).relative_to(cv.REPO / folder) for p in paths]
            for ps in (paths, lpaths):
                f = []
                for w, imgsz in runs:
                    m = YOLO(str(w)); t = next(i for i, n in m.names.items() if n == "target"); pr = []
                    for i in range(0, len(ps), 128):
                        pr += [float(r.probs.data[t]) for r in m.predict([str(x) for x in ps[i:i + 128]], imgsz=imgsz, device=device, verbose=False)]
                    f.append(found(np.array(pr), kind))
                row.append(100 * np.mean(f))
        print(f"{name:30s} " + " ".join(f"{x:18.1f}" for x in row), flush=True)


if __name__ == "__main__":
    main()
