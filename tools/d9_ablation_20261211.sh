#!/usr/bin/env bash
# Problem D9 (2026-12-11): version 3.5's pilot trained without each of its changes, five seeds at 192 px, then scored
# beside the full pilot and version 3.3's pilot. Recipes sim/shirt_render/recipes/cls_v3.5_pilot1_no*.json.
set -u
LOG=$1
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); cd "$REPO"
G() { local name=$1; shift; python -I tools/heavy_guard.py run --lane rtx "$name" -- "$@" >> "$LOG" 2>&1; }
names=()
for k in backrule near flown states prints snow; do
  G "d9_$k" python -I tools/audit/scoreboard.py train sim/shirt_render/recipes/cls_v3.5_pilot1_no$k.json --imgsz 192
  names+=("cls_v3.5_pilot1_no${k}_192")
done
G d9_score python -I tools/audit/scoreboard.py score cls_v3.5_pilot1_192 "${names[@]}" cls_v3.3_pilot1_192
G d9_op python -I tools/audit/operating_point.py cls_v3.5_pilot1_192 "${names[@]}" cls_v3.3_pilot1_192 --at 0.02,0.05
echo "[$(date +%H:%M:%S)] d9 done" >> "$LOG"
