#!/usr/bin/env bash
# Hover tests through the gazebo lane (Git Bash): bash tools/flight_model/run.sh SET "NAME options" ["NAME options" ...]
# Results: sim/flights/flight_model/SET/NAME/ (git-ignored)
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
export MSYS_NO_PATHCONV=1
if [ "$1" = _turn ]; then
  S=$2; shift 2
  for c in "$@"; do wsl -d Ubuntu-24.04 timeout 300 python3 -P ${DRONE_REPO:-/mnt/g/DroneProject}/tools/flight_model/hover_test.py ${DRONE_REPO:-/mnt/g/DroneProject}/sim/flights/flight_model/$S $c < /dev/null 2>&1 | tail -1; done
  exit 0
fi
S=$1; shift; mkdir -p sim/flights/flight_model/$S
python -I tools/heavy_guard.py run --lane gazebo hover_$S -- "$(cygpath -w "$BASH")" tools/flight_model/run.sh _turn "$S" "$@"
