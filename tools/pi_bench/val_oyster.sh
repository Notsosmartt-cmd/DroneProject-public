#!/bin/bash
# On the Pi: oyster mAP on the 300 labelled test images, FP32/ternary x float/INT8 at 320 and 640 px.
#   bash val_oyster.sh <results_dir>
set -e
OUT=$1
PY=~/venvs/yolo/bin/python
cd ~/bench
grep -q '^train:' oyster/valset/data.yaml || sed -i 's/^val: images/train: images\nval: images/' oyster/valset/data.yaml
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
            print(f"RESULT {m}_{kind}_{s}", res[f"{m}_{kind}_{s}"], flush=True)
json.dump(res, open(f"{out}/oyster_val.json", "w"), indent=2)
EOF
echo "VAL DONE"
