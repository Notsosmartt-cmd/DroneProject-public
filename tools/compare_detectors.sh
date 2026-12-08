#!/usr/bin/env bash
# Compare detector models and settings on the same recorded Gazebo flights (run in WSL, after building node/).
#
#   bash tools/compare_detectors.sh <clips file> <variant> [<variant> ...]
#
# clips file: one line per clip, "<clip.avi> <flight vision log>" (a flight run with record_video = clip.avi; its
#   run_<stamp>_vision.csv holds the true boxes).
# variant: name|model dir|extra node settings (key=value, space separated; may be empty), for example
#   float|$M/yolo11n_320_ncnn_model|
#   int8_low|$M/p320_mixaciq_int8_ncnn_model|detector_min_score=0.03 tracker_low_score=0.03
# Prints one line per variant from tools/score_replay.py. Detector size 320, colour identity, every frame processed.
set -u
CLIPS=$1
shift
BUILD=${BUILD:-$HOME/build/shirt_node_p8}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
OUT=${OUT:-$HOME/node_logs/compare}
mkdir -p "$OUT"
for v in "$@"; do
  IFS='|' read -r name model extra <<< "$v"
  args=()
  i=0
  while read -r clip flight; do
    [ -n "$clip" ] || continue
    i=$((i + 1))
    d="$OUT/${name}_$i"
    rm -rf "$d"
    # shellcheck disable=SC2086
    "$BUILD/vision_replay" "$REPO/node/config/sim.conf" video_path="$clip" detector_model="$model" detector_size=320 \
      truth_port=0 identity=colour log_dir="$d" $extra > "$d.txt" 2>&1
    args+=("$flight" "$(ls "$d"/run_*_vision.csv | head -1)")
  done < "$CLIPS"
  printf '%-14s ' "$name"
  python3 -I "$REPO/tools/score_replay.py" "${args[@]}"
done
