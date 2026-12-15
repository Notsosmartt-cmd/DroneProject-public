#!/usr/bin/env bash
# Export a scoreboard classifier's best seed to NCNN for the node (the export runs on the Pi, which has ncnn and pnnx).
#   bash tools/export_cls_ncnn.sh SCOREBOARD_NAME SIZE OUT_NAME
# The seed exported: the highest top-1 accuracy on its own validation split (results.csv), so the test splits are not
# used to choose it. Copies to sources/downloads/yolo/ncnn/OUT_NAME
# and to ~/models/OUT_NAME on the Pi.
set -eu
NAME=$1; SIZE=$2; OUT=$3
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
SEED=$(python -I - "$REPO" "$NAME" <<'PY'
import re, sys
from pathlib import Path
repo, name = sys.argv[1:]
best, seed = -1, 1
for s in range(1, 6):
    w = Path(repo) / "sim/shirt_render/runs/audit/scoreboard" / name / f"seed{s}" / "results.csv"
    if w.exists():
        rows = [l.split(",") for l in w.read_text().splitlines()[1:] if l.strip()]
        acc = max(float(r[3]) for r in rows) if rows else -1      # top-1 accuracy on its validation split
        if acc > best: best, seed = acc, s
print(seed)
PY
)
PT=$REPO/sim/shirt_render/runs/audit/scoreboard/$NAME/seed$SEED/weights/best.pt
SSH=(ssh -i "$HOME/.ssh/drone_pi" -o BatchMode=yes drone@192.168.50.2)
scp -q -i "$HOME/.ssh/drone_pi" -o BatchMode=yes "$PT" drone@192.168.50.2:/tmp/$OUT.pt
"${SSH[@]}" "cd /tmp && rm -rf ${OUT}_ncnn_model && YOLO_OFFLINE=True ~/venvs/yolo/bin/python -c \"from ultralytics import YOLO; YOLO('$OUT.pt').export(format='ncnn', imgsz=$SIZE)\" > ${OUT}_export.log 2>&1 && rm -rf ~/models/${OUT}_ncnn_model && cp -r ${OUT}_ncnn_model ~/models/${OUT}_ncnn_model"
D=$REPO/sources/downloads/yolo/ncnn/${OUT}_ncnn_model; mkdir -p "$D"
for f in metadata.yaml model.ncnn.bin model.ncnn.param; do scp -q -i "$HOME/.ssh/drone_pi" -o BatchMode=yes drone@192.168.50.2:/tmp/${OUT}_ncnn_model/$f "$D/"; done
echo "exported $NAME seed $SEED -> $D"
