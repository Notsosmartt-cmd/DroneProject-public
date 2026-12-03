"""Fine-tune the YOLO11n classifier on the rendered crops: "target shirt" or "other".

    python train_classifier.py ../../sources/downloads/yolo/yolo11n-cls.pt

Brightness varies freely during training, colour only slightly (a red shirt must not count).
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")        # no update checks or usage reporting

from ultralytics import YOLO

from data_paths import CROPS, MODEL

HERE = Path(__file__).resolve().parent


def main():
    model = YOLO(str(Path(sys.argv[1]).resolve()))
    model.train(data=str(CROPS), imgsz=128, epochs=25, patience=8, batch=256, device=0, workers=8,
                project=str(MODEL), name="shirt_cls", exist_ok=True, pretrained=True, amp=False, plots=True,
                hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5, degrees=5.0,
                seed=0)


if __name__ == "__main__":
    main()
