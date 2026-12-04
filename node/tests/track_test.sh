#!/usr/bin/env bash
# SIM_PLAN phase 5: N tracking runs against the target's true position, then the pass/fail table.
#
#   bash node/tests/track_test.sh [runs] [tracking seconds] [extra node key=value ...]
#
# Needs the simulation (sim/gazebo/run_sim.sh) and the truth bridge (tools/truth_bridge.py) running.
# Each run: the node requests Offboard, tracks for the given time, then asks PX4 for Hold.
set -u
RUNS=${1:-10}
TRACK_S=${2:-125}
shift 2 2>/dev/null || true
BUILD=${BUILD:-$HOME/build/shirt_node}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
LIST=/tmp/track_runs.txt
: > "$LIST"
for i in $(seq 1 "$RUNS"); do
  out=/tmp/track_node_$i.txt
  timeout $((TRACK_S + 60)) "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=udp run_s="$TRACK_S" "$@" > "$out" 2>&1
  csv=$(grep -o "/tmp/node_logs/run_[0-9_]*\.csv" "$out" | head -1)
  echo "run $i: $csv ($(grep -E "state .* -> stopped|run time reached" "$out" | tail -1 | sed 's/^\[ *[0-9.]*\] //'))"
  [ -n "$csv" ] && echo "$csv" >> "$LIST"
  sleep 1
done
python3 -I "$REPO/tools/score_runs.py" --min-s 120 $(cat "$LIST")
