#!/usr/bin/env bash
# Run the node's own vision code (vision_replay) on a flight clip's video and score it (docs/SIM_PLAN.md phase 10A step 7).
# Run in WSL; the clip is made first on Windows with tools/flight_score.py clip-from-render / clip-from-gazebo.
#
#   BUILD=~/build/shirt_node_routes bash tools/flight_score.sh <OUT dir> <clip name> [node key=value ...]
#
# Writes <OUT>/replay_<name>/run_*_vision.csv. Scoring needs OpenCV and numpy, which the system python3 in WSL lacks, so
# the score and the report are made on Windows afterwards:
#   python -I tools/flight_score.py score-replay <OUT>/set/clips/<name> <OUT>/replay_<name>/run_*_vision.csv \
#       <OUT>/node_replay_<name>.score.json --label node_replay_<name>
#   python -I tools/flight_score.py report <OUT>
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
OUT=$(cd "${1:?OUT dir}" && pwd)
NAME=${2:?clip name, e.g. gazebo or blender}
shift 2
BUILD=${BUILD:-$HOME/build/shirt_node_routes}
VIDEO=$OUT/$NAME.avi
[ -f "$VIDEO" ] || { echo "no $VIDEO" >&2; exit 1; }
LOG=$OUT/replay_$NAME
rm -rf "$LOG"; mkdir -p "$LOG"
# the drone camera's picture (1280 x 960) and the phase 6 settings of sim.conf; identity colour as in the flights
"$BUILD/vision_replay" "$REPO/node/config/sim.conf" video_path="$VIDEO" log_dir="$LOG" identity=colour truth_port=0 "$@" \
  2>&1 | grep -v Debug | tail -3
ls "$LOG"/run_*_vision.csv
