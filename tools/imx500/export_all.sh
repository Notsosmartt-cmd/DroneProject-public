#!/bin/bash
# Exports the AI Camera models used by the node (WSL, ~/venvs/imx). Logs to ~/imx_export_logs/.
#   setsid nohup bash tools/imx500/export_all.sh > /dev/null 2>&1 &
cd "$(dirname "$0")/../.." || exit 1
L=$HOME/imx_export_logs
mkdir -p "$L"
P=$HOME/venvs/imx/bin/python
$P tools/imx500/export_imx.py sources/downloads/yolo/yolo11n.pt 640 > "$L/yolo11n_640.log" 2>&1
echo "yolo11n_640 exit $?" >> "$L/done.txt"
$P tools/imx500/export_imx.py sim/shirt_render/runs/det_v3.2_a/det_416_1cls_s1/weights/best.pt 640 \
  sim/shirt_render/synthetic_data/v3.2_2026-12-08_camera_grid/batches/a/det/train/images > "$L/det_v32_640.log" 2>&1
echo "det_v32_640 exit $?" >> "$L/done.txt"
