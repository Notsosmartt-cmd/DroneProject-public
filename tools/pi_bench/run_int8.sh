#!/bin/bash
# On the Pi: speed of the INT8 models against FP32, and oyster accuracy (mAP on 300 labelled test images) for
# FP32/ternary x float/INT8 at 320 and 640 px. Expects ~/bench/int8/*_int8_ncnn_model and ~/bench/oyster/valset.
set -e
set -a; . /etc/environment; set +a
PY=~/venvs/yolo/bin/python
cd ~/bench
OUT=int8/results/$(date +%Y%m%d_%H%M)
mkdir -p "$OUT"
echo "power before: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
CLIP=$HOME/bench/bench_v2416_person_720x1280_30fps.mp4
for s in 320 416; do
  $PY bench_detector.py --model models/yolo11n_${s}_ncnn_model --imgsz $s --video "$CLIP" --frames 1000 --warmup 50 --out "$OUT" --tag "person_fp32_$s"
  $PY bench_detector.py --model int8/yolo11n_${s}_int8_ncnn_model --imgsz $s --video "$CLIP" --frames 1000 --warmup 50 --out "$OUT" --tag "person_int8_$s"
done
for s in 320 640; do
  for m in oyster_fp32 oyster_ternary; do
    $PY bench_detector.py --model oyster/models/${m}_${s}_ncnn_model --imgsz $s --video oyster/images --frames 300 --warmup 20 --classes all --out "$OUT" --tag "${m}_float_$s"
    $PY bench_detector.py --model int8/${m}_${s}_int8_ncnn_model --imgsz $s --video oyster/images --frames 300 --warmup 20 --classes all --out "$OUT" --tag "${m}_int8_$s"
  done
done
echo "power after speed runs: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
# Accuracy on the 300 labelled oyster test images
$PY - "$OUT" <<'EOF'
import json, sys
from ultralytics import YOLO
out = sys.argv[1]
res = {}
for s in (320, 640):
    for m in ("oyster_fp32", "oyster_ternary"):
        for kind, path in (("float", f"oyster/models/{m}_{s}_ncnn_model"), ("int8", f"int8/{m}_{s}_int8_ncnn_model")):
            r = YOLO(path, task="detect").val(data="oyster/valset/data.yaml", imgsz=s, batch=1, device="cpu",
                                              plots=False, verbose=False, project=out, name=f"val_{m}_{kind}_{s}")
            res[f"{m}_{kind}_{s}"] = {"mAP50": round(float(r.box.map50), 4), "mAP50-95": round(float(r.box.map), 4),
                                      "precision": round(float(r.box.mp), 4), "recall": round(float(r.box.mr), 4)}
            print(f"{m}_{kind}_{s}", res[f"{m}_{kind}_{s}"], flush=True)
json.dump(res, open(f"{out}/oyster_val.json", "w"), indent=2)
EOF
echo "power at end: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
echo "results in ~/bench/$OUT"
echo "ALL DONE"
