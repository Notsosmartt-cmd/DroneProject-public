#!/usr/bin/env bash
# Audit experiment (2026-12-08, finding 32): score the baseline and relabelled seed models on video test set 1 with
# the detector at 1280 px, one run at a time, then replay each run with the node's evidence cap and takeover rule.
#
#   bash tools/audit/relabel_video.sh [seeds...]        (Git Bash on Windows; default seeds 1 2 3 4 5)
#
# Needs the weights from classifier_rescore.py train (runs/audit/seed<N>) and relabel_backs.py train
# (runs/audit/relabel/seed<N>). Writes sim/shirt_render/runs/audit/video_relabel/<arm>_seed<N>/ (git-ignored) and
# runs/audit/lock_replay_video_relabel.json. About 3 minutes a run.
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
SEEDS=${*:-1 2 3 4 5}
cd "$REPO/sim/shirt_render" || exit 1
SET=synthetic_data/videotest_v1_2026-12-05_first_set
mkdir -p runs/audit/video_relabel
for seed in $SEEDS; do
  for arm in baseline relabelled; do
    if [ "$arm" = baseline ]; then w=runs/audit/seed$seed/weights/best.pt; else w=runs/audit/relabel/seed$seed/weights/best.pt; fi
    out=runs/audit/video_relabel/${arm}_seed$seed
    if [ -f "$out/summary.json" ]; then echo "have $out"; continue; fi
    echo "$(date +%H:%M:%S) $arm seed $seed"
    python video_eval.py "$w" "$SET" "$out" --imgsz 1280 >"$out.log" 2>&1 || { echo "FAILED $out"; tail -5 "$out.log"; }
  done
done
cd "$REPO" && python -I tools/audit/lock_replay.py sim/shirt_render/runs/audit/video_relabel
echo "$(date +%H:%M:%S) done"
