#!/usr/bin/env bash
# Start the patched SITL (PX4_DIR=~/PX4-gpsnoise) in its own Gazebo on partition px4sim, fly the switch test, stop
# only the processes started here. Exit 3 if another simulation is running.
set -u
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # this folder: sim/gazebo/px4_patches/test
OUT=$S/run_$(date +%Y%m%d_%H%M%S)
mkdir -p "$OUT"
exec > >(tee "$OUT/run.log") 2>&1
date
if pgrep -x px4 > /dev/null; then echo "BUSY: px4 running: $(pgrep -a -x px4)"; exit 3; fi
if GZ_PARTITION=px4sim timeout 10 gz topic -l 2>/dev/null | grep -q clock; then echo "BUSY: a world runs on px4sim"; exit 3; fi
if pgrep -f '^gz sim (--verbose|-g)' > /dev/null; then echo "BUSY: PX4-started gz sim: $(pgrep -af '^gz sim (--verbose|-g)')"; exit 3; fi

export PX4_DIR=$HOME/PX4-gpsnoise
B=$PX4_DIR/build/px4_sitl_default/bin
export PX4_GPS_ZONE_MAP=$S/zones.txt
export PX4_GPS_TRACE=$S/trace_synthetic.csv
export PX4_PARAM_MIS_TAKEOFF_ALT=10
export PX4_PARAM_SIM_GPS_ZONE=0
export PX4_PARAM_SIM_GPS_USED=10

START=$(date +%s)
setsid bash ${DRONE_REPO:-/mnt/g/DroneProject}/sim/gazebo/run_sim.sh --headless --server-gpu --no-qgc > "$OUT/sim.log" 2>&1 < /dev/null &
RUNPID=$!
echo "run_sim pid $RUNPID"

cleanup() {
  echo "stopping what this script started"
  MYPX4=$(pgrep -f "$PX4_DIR/build/px4_sitl_default/bin/px4")
  [ -n "$MYPX4" ] && kill -INT $MYPX4 2>/dev/null
  sleep 4
  MYPX4=$(pgrep -f "$PX4_DIR/build/px4_sitl_default/bin/px4"); [ -n "$MYPX4" ] && kill -9 $MYPX4 2>/dev/null
  for p in $GZPIDS; do kill "$p" 2>/dev/null; done
  sleep 2
  for p in $GZPIDS; do kill -9 "$p" 2>/dev/null; done
  kill -- -$RUNPID 2>/dev/null
  pgrep -af 'bin/px4|^gz sim' || echo "nothing left running"
}

# wait for PX4 and the gz server it uses
for _ in $(seq 1 120); do
  pgrep -f "$PX4_DIR/build/px4_sitl_default/bin/px4" > /dev/null && break
  sleep 2
done
GZPIDS=$(pgrep -f '^gz sim --verbose=1 -r -s .*shirt_lawn.sdf')
echo "my px4: $(pgrep -af "$PX4_DIR/build/px4_sitl_default/bin/px4")"
echo "my gz server: $GZPIDS"
trap cleanup EXIT

# wait until the estimator has a horizontal position
for _ in $(seq 1 90); do
  if "$B/px4-listener" vehicle_local_position -n 1 2>/dev/null | grep -q "xy_valid: True"; then break; fi
  sleep 2
done
"$B/px4-listener" vehicle_local_position -n 1 | grep -E "xy_valid|z_valid|eph|epv" | head
grep -E "GPS|gz_bridge|INFO  \[init\]|ERROR" "$OUT/sim.log" | head -20
sleep 10

python3 -u "$S/gps_switch_test.py" "$OUT"

trap - EXIT
cleanup
grep -E "GPS error switch|GPS zone map|GPS trace|ERROR|WARN|failsafe|Failsafe" "$OUT/sim.log" | head -80
LOG=$(ls -t "$PX4_DIR"/build/px4_sitl_default/rootfs/log/*/*.ulg | head -1)
echo "ulog: $LOG"
cp "$LOG" "$OUT/"
date
