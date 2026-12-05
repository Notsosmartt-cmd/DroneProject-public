#!/bin/bash
# On the Pi: INT8 body with float detection head ("int8head"): speed on the person clip and oyster images, then
# oyster mAP on the 300 labelled test images. Expects ~/bench/int8/*_int8head_ncnn_model.
set -e
set -a; . /etc/environment; set +a
PY=~/venvs/yolo/bin/python
cd ~/bench
OUT=int8/results/$(date +%Y%m%d_%H%M)_int8head
mkdir -p "$OUT"
echo "power before: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
CLIP=$HOME/bench/bench_v2416_person_720x1280_30fps.mp4
for s in 320 416; do
  $PY bench_detector.py --model int8/yolo11n_${s}_int8head_ncnn_model --imgsz $s --video "$CLIP" --frames 1000 --warmup 50 --out "$OUT" --tag "person_int8head_$s"
done
for s in 320 640; do
  for m in oyster_fp32 oyster_ternary; do
    $PY bench_detector.py --model int8/${m}_${s}_int8head_ncnn_model --imgsz $s --video oyster/images --frames 300 --warmup 20 --classes all --out "$OUT" --tag "${m}_int8head_$s"
  done
done
echo "power after speed runs: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
$PY - "$OUT" <<'EOF'
import json, sys
from ultralytics import YOLO
out = sys.argv[1]
res = {}
for s in (320, 640):
    for m in ("oyster_fp32", "oyster_ternary"):
        r = YOLO(f"int8/{m}_{s}_int8head_ncnn_model", task="detect").val(data="oyster/valset/data.yaml", imgsz=s, batch=1,
            device="cpu", plots=False, verbose=False, project=out, name=f"val_{m}_int8head_{s}")
        res[f"{m}_int8head_{s}"] = {"mAP50": round(float(r.box.map50), 4), "mAP50-95": round(float(r.box.map), 4),
                                   "precision": round(float(r.box.mp), 4), "recall": round(float(r.box.mr), 4)}
        print(f"RESULT {m}_int8head_{s}", res[f"{m}_int8head_{s}"], flush=True)
json.dump(res, open(f"{out}/oyster_val.json", "w"), indent=2)
EOF
echo "power at end: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
echo "results in ~/bench/$OUT"
echo "ALL DONE"
