#!/usr/bin/env bash
# Tracking on/off in flight (node standby = true), with a stand-in pilot switching modes from the PX4 shell.
#
#   bash node/tests/standby_test.sh [seconds per tracking leg]
#
# Needs the simulation running (sim/gazebo/run_sim.sh). Starts its own truth bridge.
# Hold stands in for the pilot's Position mode, which PX4 refuses without stick input.
#   1. node takes off and engages (as the pilot's first Offboard switch would)
#   2. pilot selects Hold: the node must stop sending and stay quiet while PX4 stays in Hold
#   3. pilot selects Offboard again: the node must re-engage and find the target again
#   4. the target feed stops: after 3 s the node asks for Hold and waits again
#   5. feed back, pilot selects Offboard: third engagement
# Each check prints pass or FAIL; the node log and CSV are in /tmp.
set -u
LEG_S=${1:-20}
BUILD=${BUILD:-$HOME/build/shirt_node}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
PX4_BIN=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
LOG=/tmp/standby_node.txt
fails=0

nav() { "$PX4_BIN/px4-listener" vehicle_status -n 1 | awk '$1 == "nav_state:" {print $2; exit}'; }
mode() { "$PX4_BIN/px4-commander" mode "$1" > /dev/null 2>&1; }
expect() {  # expect <description> <command...>
  local what=$1; shift
  if "$@"; then echo "pass  $what"; else echo "FAIL  $what"; fails=$((fails + 1)); fi
}
log_has() { grep -q "$1" "$LOG"; }
nav_is() { [ "$(nav)" = "$1" ]; }
tracked_count() { grep -c -- "-> tracking" "$LOG"; }
tracked_at_least() { [ "$(tracked_count)" -ge "$1" ]; }
start_bridge() {
  GZ_PARTITION=${GZ_PARTITION:-px4sim} python3 -I "$REPO/tools/truth_bridge.py" >> /tmp/standby_bridge.txt 2>&1 &
  BRIDGE=$!
}
: > /tmp/standby_bridge.txt

start_bridge
sleep 2
"$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=udp standby=true run_s=0 > "$LOG" 2>&1 &
NODE=$!
for _ in $(seq 1 120); do log_has "tracking engaged (1)" && break; sleep 0.5; done
expect "first engagement" log_has "tracking engaged (1)"
sleep "$LEG_S"
expect "tracked the target after engagement 1" tracked_at_least 1
n1=$(tracked_count)

echo "-- pilot selects Hold"
mode auto:loiter
sleep 2
expect "node handed back without a mode request" log_has "standby: setpoints stopped"
expect "PX4 in Hold (nav_state 4)" nav_is 4
sleep 6
expect "PX4 still in Hold after 8 s (node stayed quiet)" nav_is 4

echo "-- pilot selects Offboard"
mode offboard
sleep 2
expect "PX4 accepted Offboard (nav_state 14)" nav_is 14
expect "second engagement" log_has "tracking engaged (2)"
sleep "$LEG_S"
expect "tracked the target after engagement 2" tracked_at_least $((n1 + 1))
n2=$(tracked_count)

echo "-- target feed stops"
kill "$BRIDGE"; wait "$BRIDGE" 2>/dev/null
sleep 5
expect "node asked for Hold after the loss" log_has "standby: asking PX4 for Hold"
expect "PX4 in Hold" nav_is 4

echo "-- feed back, pilot selects Offboard"
start_bridge
sleep 2
mode offboard
sleep 2
expect "PX4 accepted Offboard" nav_is 14
expect "third engagement" log_has "tracking engaged (3)"
sleep "$LEG_S"
expect "tracked the target after engagement 3" tracked_at_least $((n2 + 1))

kill -INT "$NODE"; wait "$NODE" 2>/dev/null
kill "$BRIDGE" 2>/dev/null; wait "$BRIDGE" 2>/dev/null
expect "node never stopped for good" bash -c "! grep -q -- '-> stopped' $LOG"
echo "node log: $LOG"
grep -o "/tmp/node_logs/run_[0-9_]*\.csv" "$LOG" | head -1
echo "$fails check(s) failed"
[ "$fails" = 0 ]
