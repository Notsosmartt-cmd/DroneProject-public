#!/bin/bash
# On the Pi: export YOLO11n and YOLOv8n to NCNN at 320 and 416 px (once), then benchmark each on the clip.
#   bash run_bench.sh <clip.mp4> [cooling description]
# Expects ~/bench/yolo11n.pt (yolov8n.pt is fetched by ultralytics if missing) and ~/venvs/yolo.
set -e
set -a; . /etc/environment; set +a
CLIP=$1
COOLING=${2:-not recorded}
cd ~/bench
PY=~/venvs/yolo/bin/python
for m in yolo11n yolov8n; do
  for s in 320 416; do
    d=models/${m}_${s}_ncnn_model
    if [ ! -d "$d" ]; then
      mkdir -p models
      $PY - "$m" "$s" <<'EOF'
import shutil, sys
from pathlib import Path
from ultralytics import YOLO
m, s = sys.argv[1], int(sys.argv[2])
made = Path(YOLO(f"{m}.pt").export(format="ncnn", imgsz=s))
shutil.move(str(made), f"models/{m}_{s}_ncnn_model")
print("exported", m, s)
EOF
    fi
  done
done
OUT=results/$(date +%Y%m%d_%H%M)
mkdir -p "$OUT"
vcgencmd get_throttled
for m in yolo11n yolov8n; do
  for s in 320 416; do
    $PY bench_detector.py --model models/${m}_${s}_ncnn_model --imgsz $s --video "$CLIP" --frames 1000 --warmup 50 \
      --out "$OUT" --cooling "$COOLING"
  done
done
echo "results in ~/bench/$OUT"
