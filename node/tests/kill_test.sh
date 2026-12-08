#!/usr/bin/env bash
# SIM_PLAN phase 4 kill tests: start the node in Offboard, then kill it and check PX4 takes over.
#
#   bash node/tests/kill_test.sh [runs] [build dir] [extra node key=value ...]   (simulation already running)
#   phase 6, with the camera pipeline: bash node/tests/kill_test.sh 6 "" source=vision component=groundstation
#
# Signals rotate: INT (Ctrl-C; the node asks PX4 for Hold), KILL (node dies, no warning), STOP (node frozen
# mid-loop, as a stalled program would be). Pass: 4 s after the signal PX4 is in Hold (nav_state 4), still armed
# and above 1.5 m. Results go to /tmp/kill_tests.csv.
set -u
RUNS=${1:-10}
BUILD=${2:-$HOME/build/shirt_node}
[ -n "$BUILD" ] || BUILD=$HOME/build/shirt_node
shift 2 2>/dev/null || shift $#
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
PX4_BIN=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
SIGNALS=(INT KILL STOP)
OUT=/tmp/kill_tests.csv
echo "run,signal,nav_state,armed,alt_m,failsafe,result" > "$OUT"
passed=0

field() { "$PX4_BIN/px4-listener" "$1" -n 1 | awk -v k="$2" '$1 == k":" {print $2; exit}'; }

for i in $(seq 1 "$RUNS"); do
  sig=${SIGNALS[$(( (i - 1) % 3 ))]}
  log=/tmp/kill_node_$i.txt
  "$BUILD/shirt_node" "$REPO/node/config/sim.conf" dropouts= run_s=0 "$@" > "$log" 2>&1 &
  pid=$!
  for _ in $(seq 1 120); do grep -q "Offboard active" "$log" && break; sleep 0.5; done
  if ! grep -q "Offboard active" "$log"; then
    echo "run $i: node never reached Offboard"; kill -9 "$pid" 2>/dev/null; echo "$i,$sig,,,,,no-offboard" >> "$OUT"; continue
  fi
  sleep 5
  kill -s "$sig" "$pid"
  sleep 4
  nav=$(field vehicle_status nav_state)
  arm=$(field vehicle_status arming_state)
  fs=$(field vehicle_status failsafe)
  z=$(field vehicle_local_position z)
  alt=$(awk -v z="$z" 'BEGIN {printf "%.2f", -z}')
  [ "$sig" = STOP ] && kill -9 "$pid" 2>/dev/null
  wait "$pid" 2>/dev/null
  result=FAIL
  if [ "$nav" = 4 ] && [ "$arm" = 2 ] && awk -v a="$alt" 'BEGIN {exit !(a > 1.5)}'; then result=pass; passed=$((passed + 1)); fi
  echo "run $i: $sig -> nav_state $nav, armed $arm, altitude $alt m, failsafe $fs: $result"
  echo "$i,$sig,$nav,$arm,$alt,$fs,$result" >> "$OUT"
  sleep 2
done
echo "$passed of $RUNS passed"
[ "$passed" = "$RUNS" ]
