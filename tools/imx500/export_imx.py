"""Export a YOLO detector for the Raspberry Pi AI Camera (Sony IMX500), in WSL with ~/venvs/imx (setup_export_env.sh).

Ultralytics' imx export quantizes to 8 bits with Sony's Model Compression Toolkit, calibrating on images, adds
non-maximum suppression, and converts the model; the last step (packerOut.zip -> network.rpk) runs on the Pi with
imx500-package (tools/imx500/package_on_pi.sh).

Calibration images come from a training split only (never a test set): by default the version 3.1 batch a detector
training images. CALIB_COUNT (default 300) evenly spaced images are copied to a temporary folder first, so the
export writes nothing into the pool.

  ~/venvs/imx/bin/python tools/imx500/export_imx.py <weights.pt> <imgsz> [calibration image folder]
The result is <weights stem>_imx_model/ beside the weights (Ultralytics' place for it).
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CALIB = ROOT / "sim/shirt_render/synthetic_data/v3.1_2026-12-04_fixed_weather/batches/a/det/train/images"

weights, imgsz = Path(sys.argv[1]).resolve(), int(sys.argv[2])
calib = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else DEFAULT_CALIB
if not calib.is_dir() or not any(calib.iterdir()):
    sys.exit(f"no calibration images in {calib}")
if "test" in calib.parts or "videotest" in str(calib):
    sys.exit("calibration must come from a training split, not a test set")

java = sorted(Path.home().glob("opt/jdk-17*"))
if java:
    os.environ["JAVA_HOME"] = str(java[0])
    os.environ["PATH"] = f"{java[0]}/bin:{os.environ['PATH']}"

import shutil  # noqa: E402

from ultralytics import YOLO  # noqa: E402  (after JAVA_HOME is set)

COUNT = int(os.environ.get("CALIB_COUNT", "300"))
model = YOLO(str(weights))
if "turned" in weights.stem:
    # turn_model.py's one-sided padding is a few modules more than the stock YOLO11n's count, which is how the exporter
    # recognises the model; the operations its settings name are the same ones.
    from ultralytics.utils.export import imx as _imx
    _cfg = _imx.MCT_CONFIG["YOLO11"]["detect"]
    _n = len(list(model.model.modules()))
    _cfg["n_layers"] = _cfg["n_layers"] | set(range(_n - 12, _n + 13))
with tempfile.TemporaryDirectory() as d:
    # An evenly spaced subset of the images is copied to a temporary folder, so nothing (Ultralytics writes a
    # labels.cache beside the images it reads) is written into the pool. No labels: calibration needs images only.
    files = sorted(p for p in calib.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    step = max(1, len(files) // COUNT)
    img_dir = Path(d) / "images"
    img_dir.mkdir()
    for p in files[::step][:COUNT]:
        shutil.copy2(p, img_dir / p.name)
    # Ultralytics calibrates on the data file's val split; both splits point at the copied images.
    y = Path(d) / "calib.yaml"
    names = model.names if isinstance(model.names, dict) else dict(enumerate(model.names))
    y.write_text(f"train: {img_dir}\nval: {img_dir}\nnames:\n" + "".join(f"  {k}: {v}\n" for k, v in names.items()))
    print(f"calibration: {len(list(img_dir.iterdir()))} images from {calib}", flush=True)
    out = model.export(format="imx", imgsz=imgsz, data=str(y))
print("exported:", out)
for p in sorted(Path(out).iterdir()):
    print(f"  {p.name}  {p.stat().st_size / 1e6:.2f} MB")
