#!/usr/bin/env bash
# Start-up test (2026-12-08): N short flights that engage wherever the locked target is in the picture, up to its
# edge, then tools/score_startup.py. Between flights the drone holds while the target walks on for a random 3-15 s,
# so most flights start with the target well off centre or entering at the edge.
#
#   bash node/tests/startup_test.sh [runs] [tracking seconds] [extra node key=value ...]
#   e.g. bash node/tests/startup_test.sh 12 12 turn_correction=false
#
# Needs the simulation with shirt_turns and the truth bridge, as node/tests/vision_test.sh does.
set -u
RUNS=${1:-12}
TRACK_S=${2:-12}
shift 2 2>/dev/null || true
BUILD=${BUILD:-$HOME/build/shirt_node}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
LOG_DIR=${LOG_DIR:-$HOME/node_logs}
LIST=$LOG_DIR/startup_runs.txt
mkdir -p "$LOG_DIR"
: > "$LIST"
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
for i in $(seq 1 "$RUNS"); do
  sleep $((3 + RANDOM % 13))
  out=$LOG_DIR/startup_node_$i.txt
  timeout $((TRACK_S + 120)) "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=vision component=groundstation \
    run_s="$TRACK_S" log_dir="$LOG_DIR" offboard_lock_band=0.95 lock_wait_s=90 "$@" > "$out" 2>&1
  csv=$(grep -o "$LOG_DIR/run_[0-9_]*\.csv" "$out" | head -1)
  echo "run $i: $csv ($(grep -E "state .* -> stopped|run time reached|no vision lock" "$out" | tail -1 | sed 's/^\[ *[0-9.]*\] //'))"
  [ -n "$csv" ] && echo "$csv" >> "$LIST"
done
python3 -I "$REPO/tools/score_startup.py" $(cat "$LIST")
