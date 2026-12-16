#!/usr/bin/env bash
# Version 3.6's pilot, validation batch and near test batch, one after the other, then their crops (Git Bash, from the root):
#   bash tools/chain_v36_render.sh          takes the rtx lane for the whole run; run it again to resume (stills are kept)
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx v36_pilot -- "$(cygpath -w "$BASH")" tools/chain_v36_render.sh _turn; fi
V=sim/shirt_render/synthetic_data/v3.6_2026-12-15_real_look_and_cover/batches
for job in "pilot pilot1" "val val1" "near neartest1"; do
  set -- $job; mkdir -p "$V/$2"
  for try in 1 2 3; do            # the queue ends with 3 when memory runs short; the same command resumes
    python -I sim/shirt_render/batch_sizes.py v3.6 "$1" "$2" --run >> "$V/$2/queue.log" 2>&1 && break
    echo "$(date +%H:%M) $2 try $try stopped"; sleep 120
  done
  echo "$(date +%H:%M) $2 rendered: $(ls "$V/$2"/frames/*/still_*.png | wc -l) stills"
  python -I sim/shirt_render/prepare_v3.py "$V/$2" sources/downloads/yolo/yolo11n.pt > "$V/$2/prepare.log" 2>&1 && echo "$(date +%H:%M) $2 crops made" || echo "$(date +%H:%M) $2 PREPARE FAILED"
done
