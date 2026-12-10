#!/usr/bin/env bash
# The node's own vision code (vision_replay, sim.conf's phase 6 settings, colour identity) on several clip videos with one
# detector; scored on Windows by tools/node_det_compare.py score. Run in WSL:
#
#   BUILD=~/build/shirt_node_routes bash tools/node_det_compare.sh <log root> <detector label> <video.avi>... [-- key=value ...]
#
# Writes <log root>/<label>/<video stem>/run_*_vision.csv. Examples of the detector settings after "--":
#   (none)                                                         the stock YOLO11n of sim.conf
#   detector_model=/mnt/g/DroneProject/sources/downloads/yolo/ncnn/det_v32ft416_320_ncnn_model   the tuned one
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
ROOT=${1:?log root}; LABEL=${2:?detector label}; shift 2
VIDEOS=()
while [ $# -gt 0 ] && [ "$1" != "--" ]; do VIDEOS+=("$1"); shift; done
[ "${1:-}" = "--" ] && shift
BUILD=${BUILD:-$HOME/build/shirt_node_dettune}  # has detector_resize (2026-12-09)
for v in "${VIDEOS[@]}"; do
  [ -f "$v" ] || { echo "no $v" >&2; continue; }
  name=$(basename "$v" .avi)
  log=$ROOT/$LABEL/$name
  rm -rf "$log"; mkdir -p "$log"
  "$BUILD/vision_replay" "$REPO/node/config/sim.conf" video_path="$v" log_dir="$log" identity=colour truth_port=0 "$@" \
    2>&1 | grep -v Debug | tail -1 | sed "s|^|$LABEL $name: |"
done
