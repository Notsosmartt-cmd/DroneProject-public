#!/usr/bin/env bash
# SIM_PLAN phase 6: N tracking runs with the camera, detector, tracker, identity check and lock-and-remember in the
# loop, then the table from tools/score_vision.py.
#
#   bash node/tests/vision_test.sh [runs] [tracking seconds] [extra node key=value ...]
#   e.g. bash node/tests/vision_test.sh 10 125 identity=colour
#
# Needs the simulation with the phase 6 world (sim/gazebo/run_sim.sh --world shirt_turns) and the truth bridge
# (tools/truth_bridge.py --world shirt_turns) for the logs. Each run: the node takes off if needed, requests
# Offboard, tracks for the given time, then asks PX4 for Hold. The node acts as the ground station in simulation
# (component=groundstation), since PX4 will not arm without one.
set -u
RUNS=${1:-10}
TRACK_S=${2:-125}
shift 2 2>/dev/null || true
BUILD=${BUILD:-$HOME/build/shirt_node}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
LOG_DIR=${LOG_DIR:-$HOME/node_logs}   # survives a WSL restart (/tmp does not)
LIST=$LOG_DIR/vision_runs.txt
mkdir -p "$LOG_DIR"
: > "$LIST"
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
for i in $(seq 1 "$RUNS"); do
  out=$LOG_DIR/vision_node_$i.txt
  timeout $((TRACK_S + 90)) "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=vision component=groundstation \
    run_s="$TRACK_S" log_dir="$LOG_DIR" "$@" > "$out" 2>&1
  csv=$(grep -o "$LOG_DIR/run_[0-9_]*\.csv" "$out" | head -1)
  echo "run $i: $csv ($(grep -E "state .* -> stopped|run time reached" "$out" | tail -1 | sed 's/^\[ *[0-9.]*\] //'))"
  [ -n "$csv" ] && echo "$csv" >> "$LIST"
  sleep 2  # log names are per second
done
python3 -I "$REPO/tools/score_vision.py" --min-s $((TRACK_S - 5)) $(cat "$LIST")
