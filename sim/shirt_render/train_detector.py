"""Fine-tune the person detector from a data recipe (vision track step 14; pools are never merged, docs/DATA_POOLS.md).

    python train_detector.py recipes/NAME.json [--imgsz 416] [--epochs 40] [--seed 1] [--single-class]

pools.py checks the recipe and writes runs/NAME/data.yaml listing the pool folders (images and YOLO labels, read in
place). --single-class trains one class, "person", from boxes of any class (the stock COCO detector's job, fine-tuned for
what the drone sees: people small, far, partly hidden, in fog and rain, from 2-13 m up); without it the recipe's own
three box classes are trained (the combined detector of the tracking design). Starts from the stock yolo11n weights, so
the COCO training is kept underneath. Writes runs/NAME/det_<imgsz>[_1cls]_s<seed>/.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

from ultralytics import YOLO

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pools import build  # noqa: E402


def main():
    argv = sys.argv[1:]
    opts = {"--imgsz": "416", "--epochs": "40", "--seed": "1"}
    for k in list(opts):
        if k in argv:
            i = argv.index(k)
            opts[k] = argv[i + 1]
            del argv[i:i + 2]
    single = "--single-class" in argv
    argv = [a for a in argv if a != "--single-class"]
    recipe_path = Path(argv[0])
    recipe = json.loads(recipe_path.read_text())
    data = build(recipe_path)
    imgsz, epochs, seed = int(opts["--imgsz"]), int(opts["--epochs"]), int(opts["--seed"])
    name = f"det_{imgsz}{'_1cls' if single else ''}_s{seed}"
    model = YOLO(str(HERE.parent.parent / "sources" / "downloads" / "yolo" / "yolo11n.pt"))
    model.train(data=str(data), imgsz=imgsz, epochs=epochs, patience=12, batch=32, device=0, workers=4, seed=seed,
                single_cls=single, project=str(HERE / "runs" / recipe["name"]), name=name, exist_ok=True, plots=False,
                hsv_h=0.008, hsv_s=0.4, hsv_v=0.4, mosaic=1.0, scale=0.5, fliplr=0.5, close_mosaic=5, verbose=False)
    print("WEIGHTS", HERE / "runs" / recipe["name"] / name / "weights" / "best.pt")


if __name__ == "__main__":
    main()
