"""Render, prepare, train, score and record the current data version, in order.

    python run_current.py ../../sources/downloads notes.md

The first argument is the folder holding yolo/ and boohoo-bmm99297/. Stops at the first
failing step. A copy of notes.md heads the version's MANIFEST.md.
"""
import subprocess
import sys
import time
from pathlib import Path

from data_paths import CURRENT, FIRST, HERE, MODEL


def main():
    downloads, notes = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    start_weights = downloads / "yolo" / "yolo11n-cls.pt"
    detector = downloads / "yolo" / "yolo11n.pt"
    reference = downloads / "boohoo-bmm99297"
    new = MODEL / "shirt_cls" / "weights" / "best.pt"
    old = FIRST / "model" / "shirt_cls" / "weights" / "best.pt"
    steps = [("render", ["render_all.py"]),
             ("prepare", ["prepare_classifier.py"]),
             ("train", ["train_classifier.py", str(start_weights)]),
             ("score first model on new test", ["eval_classifier.py", str(old), str(detector), str(reference), "_first_model"]),
             ("score new model", ["eval_classifier.py", str(new), str(detector), str(reference)]),
             ("blank shirt check", ["ablation.py", str(new)]),
             ("manifest", ["make_manifest.py", str(CURRENT), str(notes)])]
    MODEL.mkdir(parents=True, exist_ok=True)
    (CURRENT / "notes.md").write_text(notes.read_text(encoding="utf-8"), encoding="utf-8")
    for name, command in steps:
        began = time.time()
        with open(MODEL / f"log_{name.replace(' ', '_')}.txt", "w") as log:
            code = subprocess.run([sys.executable, str(HERE / command[0]), *command[1:]], cwd=HERE,
                                  stdout=log, stderr=subprocess.STDOUT).returncode
        print(f"{name}: exit {code} in {time.time() - began:.0f} s", flush=True)
        if code:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
