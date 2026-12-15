#!/usr/bin/env bash
# Simulation only. Run under tools/heavy_guard.py's Gazebo lane.
set -uo pipefail
cd /mnt/g/DroneProject || exit 1
PX4="$HOME/PX4-Autopilot/build/px4_sitl_default/bin"
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
SUFFIX=${QAV_USE_FLIGHT_GAINS:+_flight_gains}
[ "${QAV_TEST_ROLL_P_ONLY:-0}" != 1 ] || SUFFIX=_flight_gains_roll_p_only
SIMLOG="$HOME/node_logs/model_qav250_firstflight_review${SUFFIX}.log"
OUT="/mnt/g/DroneProject/data/first-flight-review/qav250-simulation-review${SUFFIX}.txt"
exec > >(tee "$OUT") 2>&1
if pgrep -x px4 >/dev/null; then echo 'Another PX4 is running; stopping without changes'; exit 1; fi
bash sim/gazebo/run_sim.sh --world scene_grass_trees --model qav250 --headless --no-qgc > "$SIMLOG" 2>&1 &
SIMPID=$!
cleanup() {
  if "$PX4/px4-param" show EKF2_GPS_CTRL >/dev/null 2>&1; then
    for entry in "${SAVED_GAINS[@]:-}"; do
      [ -z "$entry" ] || "$PX4/px4-param" set "${entry%%=*}" "${entry#*=}"
    done
    [ -z "${OLDGPS:-}" ] || "$PX4/px4-param" set EKF2_GPS_CTRL 0
    [ -z "${OLDEV:-}" ] || "$PX4/px4-param" set EKF2_EV_CTRL "$OLDEV"
    [ -z "${OLDGF:-}" ] || "$PX4/px4-param" set GF_ACTION "$OLDGF"
    "$PX4/px4-param" save
    sleep 2
  fi
  bash sim/gazebo/stop_sim.sh >/dev/null 2>&1 || true
}
trap cleanup EXIT
for _ in $(seq 1 180); do
  grep -q 'Startup script returned successfully' "$SIMLOG" && break
  kill -0 "$SIMPID" 2>/dev/null || { echo 'Simulation exited during startup'; exit 1; }
  sleep 1
done
grep -q 'Startup script returned successfully' "$SIMLOG" || { echo 'Simulation startup timed out'; exit 1; }
get_param() { "$PX4/px4-param" show "$1" | awk '/ : /{print $NF; exit}'; }
OLDGPS=$(get_param EKF2_GPS_CTRL); OLDEV=$(get_param EKF2_EV_CTRL); OLDGF=$(get_param GF_ACTION)
printf 'Simulator saved values: EKF2_GPS_CTRL=%s EKF2_EV_CTRL=%s GF_ACTION=%s; GPS will return to 0, its value before this review.\n' "$OLDGPS" "$OLDEV" "$OLDGF"
[ -n "$OLDGPS" ] && [ -n "$OLDEV" ] && [ -n "$OLDGF" ] || { echo 'Could not read simulator parameters'; exit 1; }
# A preceding optical-flow simulation disabled GPS. Turn GPS on and its external-vision fusion off;
# disable geofencing inside this test simulation only because it inherited a different scenario's fence.
"$PX4/px4-param" set EKF2_GPS_CTRL 7
"$PX4/px4-param" set EKF2_EV_CTRL 0
"$PX4/px4-param" set GF_ACTION 0
SAVED_GAINS=()
if [ "${QAV_USE_FLIGHT_GAINS:-0}" = 1 ]; then
  # These are the physical flight log's rate gains, applied ONLY to the estimated simulator model.
  for entry in MC_ROLLRATE_P=0.15 MC_ROLLRATE_I=0.2 MC_ROLLRATE_D=0.003 MC_PITCHRATE_P=0.15 MC_PITCHRATE_I=0.2 MC_PITCHRATE_D=0.003 MC_YAWRATE_P=0.2 MC_YAWRATE_I=0.1 MC_YAWRATE_D=0 MPC_THR_HOVER=0.5; do
    name=${entry%%=*}; value=${entry#*=}; old=$(get_param "$name")
    [ -n "$old" ] || { echo "Could not read $name"; exit 1; }
    SAVED_GAINS+=("$name=$old")
    "$PX4/px4-param" set "$name" "$value"
  done
  if [ "${QAV_TEST_ROLL_P_ONLY:-0}" = 1 ]; then
    echo 'Changing only simulated roll-rate P from 0.15 to 0.076.'
    "$PX4/px4-param" set MC_ROLLRATE_P 0.076
  fi
fi
for _ in $(seq 1 100); do grep -q 'home set' "$SIMLOG" && break; sleep 1; done
grep -q 'home set' "$SIMLOG" || { echo 'No simulated home position'; exit 1; }
sleep 5
python3 tools/model_flight.py --world scene_grass_trees --drone qav250_0 --hover 30
result=$?
echo "Flight driver exit code: $result"
exit "$result"
