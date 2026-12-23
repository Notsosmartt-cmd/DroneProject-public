#!/usr/bin/env bash
# One-button take-off tests, all in one turn of the gazebo lane, about 2 minutes a scenario (Git Bash on the PC).
#   bash tools/one_button/run.sh NAME SCENARIO [SCENARIO ...]        results: sim/flights/one_button/NAME/ (git-ignored)
# A scenario that already has its flight log is skipped. Scores: tools/one_button/score.py.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
if [ "$1" = _turn ]; then
  OUT=$2; shift 2
  for s in "$@"; do
    [ -f "$OUT/$s/flight.ulg" ] && continue
    MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 timeout 600 python3 -I ${DRONE_REPO:-/mnt/g/DroneProject}/tools/one_button/one_button_test.py "${DRONE_REPO:-/mnt/g/DroneProject}/$OUT" "$s" > "$OUT/$s.txt" 2>&1 < /dev/null
    grep -q "PX4 not ready" "$OUT/$s.txt" && bad=$((${bad:-0} + 1)) || bad=0
    echo "$(date +%H:%M) $s: $(grep -E '^(saved|error)' "$OUT/$s.txt" | head -1)"
    [ "$bad" -ge 2 ] && { echo "two starts failed in a row: stopped"; exit 1; }
  done
  exit 0
fi
OUT=sim/flights/one_button/$1; shift; mkdir -p "$OUT"
python -I tools/heavy_guard.py run --lane gazebo one_button -- "$(cygpath -w "$BASH")" tools/one_button/run.sh _turn "$OUT" "$@"
MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 python3 ${DRONE_REPO:-/mnt/g/DroneProject}/tools/one_button/score.py "${DRONE_REPO:-/mnt/g/DroneProject}/$OUT"
