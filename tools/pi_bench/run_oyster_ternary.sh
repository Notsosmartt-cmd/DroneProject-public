#!/bin/bash
# On the Pi: the oyster YOLO11n, full precision vs its ternary (QAT, baked) version, exported to NCNN and timed
# at 320, 640 and 960 px on oyster test images. Expects ~/bench/oyster/{oyster_fp32.pt,oyster_ternary.pt,images/}.
#   bash run_oyster_ternary.sh [frames=300]
set -e
set -a; . /etc/environment; set +a
FRAMES=${1:-300}
cd ~/bench/oyster
PY=~/venvs/yolo/bin/python
for m in oyster_fp32 oyster_ternary; do
  for s in 320 640 960; do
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
echo "power before: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
for s in 320 640 960; do
  for m in oyster_fp32 oyster_ternary; do
    $PY ~/bench/bench_detector.py --model models/${m}_${s}_ncnn_model --imgsz $s --video images \
      --frames "$FRAMES" --warmup 20 --classes all --out "$OUT" --tag "${m}_${s}" --cooling "not recorded"
  done
done
echo "power after: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
ls -la models/*/model.ncnn.bin
echo "results in ~/bench/oyster/$OUT"
echo "ALL DONE"
