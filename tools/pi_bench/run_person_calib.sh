#!/bin/bash
# On the Pi: score the person YOLO11n float and INT8 variants on the labelled v2416 test set (259 frames).
#   bash run_person_calib.sh   (expects ~/bench/person_testset, ~/bench/pv/*, ~/bench/models, ~/bench/int8)
set -e
PY=~/venvs/yolo/bin/python
cd ~/bench
OUT=pv/results/$(date +%Y%m%d_%H%M)
mkdir -p "$OUT"
echo "power before: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
for s in 320 416; do
  $PY score_person_testset.py person_testset "$OUT/person_calib_$s.json" $s \
    models/yolo11n_${s}_ncnn_model int8/yolo11n_${s}_int8_ncnn_model int8/yolo11n_${s}_int8head_ncnn_model \
    $(ls -d pv/p${s}_*_ncnn_model)
done
echo "power after: $(vcgencmd get_throttled) $(vcgencmd measure_temp)"
echo "results in ~/bench/$OUT"
echo "ALL DONE"
