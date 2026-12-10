#!/bin/bash
# Scores the exported AI Camera models on video test set 1 (WSL, ~/venvs/imx), every fifth frame (the 8-bit model
# runs about 2.2 s a frame on the PC's CPU), both models side by side. Results in
# tools/audit/results/2026-12-09/imx_video_*.json, logs in ~/imx_export_logs/.
cd "$(dirname "$0")/../.." || exit 1
L=$HOME/imx_export_logs
P=$HOME/venvs/imx/bin/python
R=tools/audit/results/2026-12-09
score() {  # name, .pt, imx folder
  CUDA_VISIBLE_DEVICES="" $P tools/imx500/score_imx_video.py "$R/imx_video_$1.json" --pt "$2" --imx "$3" \
    --modes lb320,sq640,imx --stride 5 > "$L/score_$1.log" 2>&1
  echo "score_$1 exit $?" >> "$L/score_done.txt"
}
score yolo11n sources/downloads/yolo/yolo11n.pt sources/downloads/yolo/yolo11n_imx_model &
score det_v32 sim/shirt_render/runs/det_v3.2_a/det_416_1cls_s1/weights/best.pt \
  sim/shirt_render/runs/det_v3.2_a/det_416_1cls_s1/weights/best_imx_model &
wait
