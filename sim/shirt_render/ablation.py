"""Does the classifier rely on the print? Re-render test scenes with a blank shirt and compare.

    python ablation.py runs/shirt_cls/weights/best.pt

The first 200 test scenes (seed 909) are rendered again with the heart and sleeve lettering
removed from the target's shirt; fabric, fade and colour stay the same. Both versions are
cut and degraded identically, and the target crops are scored with the trained classifier.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import numpy as np

import prepare_classifier as prep
from data_paths import CROPS, MODEL, SCENES

HERE = Path(__file__).resolve().parent
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
WORK = SCENES / "_ablation"                       # no meta.json at its top, so preparation ignores it
COUNT = 200


def main():
    reference = sys.argv[2] if len(sys.argv) > 2 else str(HERE.parent.parent / "sources/downloads/boohoo-bmm99297/bmm99297_cobalt_xl.jpg")
    subprocess.run([sys.executable, str(HERE / "make_textures.py"), reference, "--blank"], check=True, cwd=HERE)
    folder = WORK / "test"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, SHIRT_TEXTURES=str(HERE / "out" / "blank"))
    with open(folder / "log.txt", "w") as log:
        subprocess.run([BLENDER, "--background", "--python-exit-code", "1", "--python", str(HERE / "walk_scene.py"), "--",
                        "--stills", str(COUNT), "--frames", "0", "--seed", "909", "--out", f"{(WORK / 'test').relative_to(HERE).as_posix()}"],
                       check=True, stdout=log, stderr=subprocess.STDOUT, cwd=HERE, env=env)
    prep.SOURCE, prep.OUT = WORK, WORK / "crops"
    for kind in ("target", "other"):
        (prep.OUT / "test" / kind).mkdir(parents=True, exist_ok=True)
    for sub in ("images", "labels"):
        (folder / sub).mkdir(exist_ok=True)
    meta = json.loads((folder / "meta.json").read_text())
    rows = []
    for n, item in enumerate(meta["images"]):
        rows += prep.one(("test", n, item, meta["width"], meta["height"]))

    from ultralytics import YOLO
    from eval_classifier import classifier_scores
    model = YOLO(sys.argv[1])
    threshold = json.loads((MODEL / "shirt_eval.json").read_text())["classifier"]["threshold"]
    blank = {r[2]: r for r in rows if r[1] == "target"}
    printed = {n: CROPS / "test" / "target" / n for n in blank}
    names = [n for n in blank if printed[n].exists()]
    a = classifier_scores(model, [str(printed[n]) for n in names])
    b = classifier_scores(model, [str(prep.OUT / "test" / "target" / n) for n in names])
    distance = np.array([float(blank[n][4]) for n in names])
    result = {"scenes": COUNT, "paired_target_crops": len(names), "threshold": threshold}
    for label, mask in (("all", distance > 0), ("under 10 m", distance < 10), ("10 m and over", distance >= 10)):
        result[label] = {"with print accepted": round(float((a[mask] >= threshold).mean()), 3),
                         "blank shirt accepted": round(float((b[mask] >= threshold).mean()), 3),
                         "crops": int(mask.sum())}
    (MODEL / "ablation.json").write_text(json.dumps(result, indent=1))
    print("ABLATION", json.dumps(result))


if __name__ == "__main__":
    main()
