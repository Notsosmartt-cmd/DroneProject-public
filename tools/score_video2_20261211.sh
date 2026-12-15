#!/usr/bin/env bash
# Score video test set 2 once its render ends (2026-12-11): the adopted shirt classifier, the version 3.5 pilot's best seed,
# the version 3.3 pilot and the truth "oracle", at the detector's 640 px and at stride 2 (7.5 frames a second, near the
# Pi's 7.7). video_eval.py runs the older lock-and-remember rule, not the node's per-second rule, and no torso classifier.
set -u
LOG=$1; RLOG=$2
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
SR=$REPO/sim/shirt_render; SET=$SR/synthetic_data/videotest_v2_2026-12-10_goal_follow
OUT=$REPO/tools/audit/results/2026-12-11/video2
W=$SR/runs/audit/scoreboard
log() { echo "[$(date +%H:%M:%S)] $*" >> "$LOG"; }
until grep -q "ALL DONE" "$RLOG"; do sleep 60; done
cd "$SR"
for m in "oracle:oracle:128" "v32a:$W/cls_v3.2_a_128/seed1/weights/best.pt:128" "v35:$W/cls_v3.5_pilot1_192/seed5/weights/best.pt:192" "v33:$W/cls_v3.3_pilot1_192/seed1/weights/best.pt:192"; do
  IFS=: read name model size <<< "$m"
  log "score $name"
  python -I "$REPO/tools/heavy_guard.py" run --lane rtx "video2_$name" -- python video_eval.py "$model" "$SET" "$OUT/$name" --imgsz 640 --stride 2 --cls-imgsz "$size" >> "$LOG" 2>&1
done
log "scoring done"
