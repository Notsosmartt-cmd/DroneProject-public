#!/usr/bin/env bash
# Audit experiment (2026-12-08, vision track step 3): score the seed models of one classifier input size on video test
# set 1 with the detector at 1280 px, one run at a time, then replay each run with the node's evidence cap and takeover
# rule. Compare with the 128 px baseline runs in runs/audit/video_relabel/baseline_seed<N> (relabel_video.sh).
#
#   bash tools/audit/size_video.sh SIZE [seeds...]        (Git Bash on Windows; default seeds 1 2 3 4 5)
#
# Needs the weights from input_size.py train (runs/audit/size<SIZE>/seed<N>). Writes
# sim/shirt_render/runs/audit/video_size<SIZE>/size<SIZE>_seed<N>/ (git-ignored) and
# runs/audit/lock_replay_video_size<SIZE>.json. About 4 minutes a run.
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
SIZE=$1; shift
SEEDS=${*:-1 2 3 4 5}
cd "$REPO/sim/shirt_render" || exit 1
SET=synthetic_data/videotest_v1_2026-12-05_first_set
mkdir -p runs/audit/video_size$SIZE
for seed in $SEEDS; do
  w=runs/audit/size$SIZE/seed$seed/weights/best.pt
  out=runs/audit/video_size$SIZE/size${SIZE}_seed$seed
  if [ -f "$out/summary.json" ]; then echo "have $out"; continue; fi
  echo "$(date +%H:%M:%S) size $SIZE seed $seed"
  python video_eval.py "$w" "$SET" "$out" --imgsz 1280 --cls-imgsz "$SIZE" >"$out.log" 2>&1 || { echo "FAILED $out"; tail -5 "$out.log"; }
done
cd "$REPO" && python -I tools/audit/lock_replay.py sim/shirt_render/runs/audit/video_size$SIZE >/dev/null
echo "$(date +%H:%M:%S) done"
