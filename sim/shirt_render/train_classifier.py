"""Fine-tune the YOLO11n classifier from a data recipe (pools are never merged; docs/DATA_POOLS.md).

    python train_classifier.py recipes/NAME.json ../../sources/downloads/yolo/yolo11n-cls.pt [--epochs 25]

pools.py checks the recipe against data_pools.json and builds runs/NAME/view (hard links) with view.json recording
where every image came from; the model is written to runs/NAME/cls/. Classes come from the folders, so a two-class
(identity2) and a three-class (evidence3) recipe both work. Brightness varies freely during training, colour only
slightly (a red shirt must not count). With three classes, classes are balanced by resampling the smaller ones
(hard links, so no copies) up to three times their size, so no class wins by being common and a rare one is not memorised.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")        # no update checks or usage reporting

from ultralytics import YOLO

from pools import build

HERE = Path(__file__).resolve().parent


def balance(train_dir, cap=3):
    """Hard-link extra copies of the smaller classes toward the largest (training split only), at most `cap` times a
    class's own size: a rare class (version 3's cant_tell is 2-5% of crops) copied fifteen-fold would be memorised."""
    counts = {d.name: len(list(d.glob("*.jpg"))) for d in train_dir.iterdir() if d.is_dir()}
    if len(counts) < 3:
        return counts
    top = max(counts.values())
    for cls, n in counts.items():
        files = sorted((train_dir / cls).glob("*.jpg"))
        k = 0
        while n + k < min(top, cap * n) and files:
            src = files[k % len(files)]
            os.link(src, train_dir / cls / f"dup{k // len(files)}_{src.name}")
            k += 1
    return {d.name: len(list(d.glob("*.jpg"))) for d in train_dir.iterdir() if d.is_dir()}


def main():
    argv = sys.argv[1:]
    epochs = 25
    if "--epochs" in argv:
        k = argv.index("--epochs")
        epochs = int(argv[k + 1])
        del argv[k:k + 2]
    recipe_path, base = Path(argv[0]), Path(argv[1]).resolve()
    recipe = json.loads(recipe_path.read_text())
    view = build(recipe_path)
    out = HERE / "runs" / recipe["name"]
    counts = balance(view / "train")
    (out / "train_counts.json").write_text(json.dumps({"after balancing": counts}, indent=1))
    model = YOLO(str(base))
    model.train(data=str(view), imgsz=128, epochs=epochs, patience=8, batch=256, device=0, workers=8,
                project=str(out), name="cls", exist_ok=True, pretrained=True, amp=False, plots=True,
                hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5, degrees=5.0,
                seed=0)


if __name__ == "__main__":
    main()
