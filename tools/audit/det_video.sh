#!/usr/bin/env bash
# Vision track step 14: a detector on video test set 1 at the Pi's input sizes, with perfect classifier labels ("oracle"),
# so the result is the detector's alone; then recall of the target by distance (recall_by_distance.py).
#
#   bash tools/audit/det_video.sh WEIGHTS NAME [sizes...]      (Git Bash; default sizes 320 416)
#
# Writes sim/shirt_render/runs/audit/det_<NAME>_<size>/ (git-ignored).
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
W=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); NAME=$2; shift 2
SIZES=${*:-320 416}
cd "$REPO/sim/shirt_render" || exit 1
for s in $SIZES; do
  out=runs/audit/det_${NAME}_$s
  if [ -f "$out/summary.json" ]; then echo "have $out"; continue; fi
  echo "$(date +%H:%M:%S) $NAME at $s px"
  python video_eval.py oracle synthetic_data/videotest_v1_2026-12-05_first_set "$out" --imgsz "$s" --detector "$W" > "$out.log" 2>&1 \
    || { echo "FAILED $out"; tail -5 "$out.log"; }
done
cd "$REPO" && python -I tools/audit/recall_by_distance.py $(for s in $SIZES; do echo audit/det_${NAME}_$s; done)
