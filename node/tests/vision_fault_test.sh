#!/usr/bin/env bash
# SIM_PLAN phase 6 faults with the camera pipeline in the loop (the hiding box in the world is the hiding test; the
# crossing figure is the switching test; both are scored by vision_test.sh):
#   out of view: the camera sees nothing for 0.5 s at 20 s, 2 s at 40 s and 5 s at 60 s after Offboard starts
#   (node setting blind=). Expect lost -> tracking, holding -> tracking, then stopped after 3 s and PX4 in Hold.
#
#   bash node/tests/vision_fault_test.sh [extra node key=value ...]
#   (simulation with the shirt_turns world and the truth bridge running)
# Killing the node: bash node/tests/kill_test.sh 6 "" source=vision component=groundstation
set -u
BUILD=${BUILD:-$HOME/build/shirt_node}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
LOG_DIR=${LOG_DIR:-$HOME/node_logs}
mkdir -p "$LOG_DIR"
out=$LOG_DIR/vision_fault_blind.txt
timeout 150 "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=vision component=groundstation run_s=80 \
  blind=20:0.5,40:2,60:5 log_dir="$LOG_DIR" "$@" > "$out" 2>&1
echo "=== out of view 0.5 s at 20 s, 2 s at 40 s, 5 s at 60 s"
grep -E "Offboard active|state |run time|Hold|PX4 mode" "$out" | sed 's/^/  /'
