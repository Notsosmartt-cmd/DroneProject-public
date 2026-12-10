#!/usr/bin/env bash
# Take off, hover and land in a Gazebo copy of a Blender scene, and measure how fast the simulation runs
# (docs/SIM_PLAN.md phase 10A, steps 2 and 4). Run in WSL:
#
#   bash tools/scene_flight.sh <scene> [hover seconds, default 40] [run_sim.sh options, default --server-software]
#
# It starts the simulation with the project's one start command (sim/gazebo/run_sim.sh --world scene_<scene>
# --headless), so it refuses to run while another simulation is up. PX4 will not arm without a ground station
# (NAV_DLL_ACT), so that parameter is set to 0 for the flight, then put back and saved. Output: one summary block;
# the full log is ~/node_logs/scene_<scene>_flight.log.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
SCENE=${1:?scene name, e.g. grass_trees}
HOVER=${2:-40}
shift; shift 2>/dev/null || true
OPTS=${*:---server-software}
WORLD=scene_$SCENE
# --model qav250 among the options: the QAV250 model (SIM_PLAN phase 10 step 4); its camera for the frame-rate count
DRONE=x500_mono_cam_0
case " $OPTS " in *" qav250 "*|*" gz_qav250 "*) DRONE=qav250_0 ;; esac
# a site world (make_world.py --site, SIM_PLAN phase 10 step 2) is named in full: bash tools/scene_flight.sh site_home 20 --no-qgc
case "$SCENE" in site_*) WORLD=$SCENE ;; esac
BIN=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
LOG=$HOME/node_logs/${WORLD}_flight.log
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
mkdir -p "$HOME/node_logs"

if pgrep -x px4 > /dev/null || gz topic -l 2>/dev/null | grep -q "^/world/.*/clock"; then
  echo "a simulation is already running on partition $GZ_PARTITION; not starting another" >&2
  exit 1
fi

field() { "$BIN/px4-listener" "$1" -n 1 2>/dev/null | awk -v k="$2:" '$1 == k {print $2; exit}'; }

# shellcheck disable=SC2086
bash "$REPO/sim/gazebo/run_sim.sh" --world "$WORLD" --headless $OPTS > "$LOG" 2>&1 &
START=$(date +%s)
# Without a ground station (QGroundControl closed, or --no-qgc) PX4 never reports "Ready for takeoff" while NAV_DLL_ACT is
# set ("Preflight Fail: No connection to the GCS", 2026-12-09), so the parameter is set to 0 as soon as PX4's shell is up.
for _ in $(seq 1 240); do grep -q "Startup script returned successfully" "$LOG" && break; sleep 1; done
OLD_DLL=$("$BIN/px4-param" show NAV_DLL_ACT 2>/dev/null | awk '/NAV_DLL_ACT/ {print $NF}')
"$BIN/px4-param" set NAV_DLL_ACT 0 > /dev/null
for _ in $(seq 1 240); do grep -q "Ready for takeoff" "$LOG" && break; sleep 1; done
if ! grep -q "Ready for takeoff" "$LOG"; then
  echo "PX4 was not ready after 240 s; see $LOG" >&2
  "$BIN/px4-param" set NAV_DLL_ACT "${OLD_DLL:-2}" > /dev/null; "$BIN/px4-param" save > /dev/null 2>&1; sleep 2
  bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null
  exit 1
fi
READY=$(( $(date +%s) - START ))
TAKEOFF_ALT=$("$BIN/px4-param" show MIS_TAKEOFF_ALT 2>/dev/null | awk '/MIS_TAKEOFF_ALT/ {print $NF}')
sleep 2
GROUND_Z=$(field vehicle_local_position z)
"$BIN/px4-commander" takeoff > /dev/null
for _ in $(seq 1 40); do
  Z=$(field vehicle_local_position z)
  awk -v z="${Z:-0}" -v g="${GROUND_Z:-0}" 'BEGIN {exit !(g - z > 2.0)}' && break
  sleep 1
done
sleep 5
HOVER_Z=$(field vehicle_local_position z)
RATE=$(python3 -I "$REPO/tools/gz_rate.py" "$WORLD" "$HOVER" "$DRONE")
END_X=$(field vehicle_local_position x); END_Y=$(field vehicle_local_position y); END_Z=$(field vehicle_local_position z)
SERVER=$(pgrep -f "^gz sim --verbose" | head -1)
CPU=$(ps -o pcpu= -p "$SERVER" | tr -d ' '); RSS=$(ps -o rss= -p "$SERVER" | tr -d ' ')
"$BIN/px4-commander" land > /dev/null
LANDED=no
for _ in $(seq 1 60); do
  [ "$(field vehicle_status arming_state)" = 1 ] && { LANDED=yes; break; }
  sleep 1
done
LAND_Z=$(field vehicle_local_position z)
# Put the parameter back and make PX4 write it to its parameter file before it is stopped. On 2026-12-08 PX4 was
# stopped straight after the set, the file kept 0, and the next simulation started with it.
"$BIN/px4-param" set NAV_DLL_ACT "${OLD_DLL:-2}" > /dev/null
"$BIN/px4-param" save > /dev/null 2>&1
sleep 2
NOW_DLL=$("$BIN/px4-param" show NAV_DLL_ACT 2>/dev/null | awk '/NAV_DLL_ACT/ {print $NF}')
bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1

echo "world $WORLD ($OPTS), ready for takeoff after $READY s"
[ -f "$REPO/sim/gazebo/worlds/$WORLD.json" ] && tr -d '\n' < "$REPO/sim/gazebo/worlds/$WORLD.json" | sed 's/  */ /g' && echo
echo "takeoff height asked for (MIS_TAKEOFF_ALT, as PX4 has it saved): ${TAKEOFF_ALT:-?} m"
echo "height above the start: hover $(awk -v z="${HOVER_Z:-0}" -v g="${GROUND_Z:-0}" 'BEGIN {printf "%.2f", g - z}') m," \
     "after $HOVER s $(awk -v z="${END_Z:-0}" -v g="${GROUND_Z:-0}" 'BEGIN {printf "%.2f", g - z}') m at x ${END_X:-?} y ${END_Y:-?};" \
     "after landing $(awk -v z="${LAND_Z:-0}" -v g="${GROUND_Z:-0}" 'BEGIN {printf "%.2f", g - z}') m; landed and disarmed: $LANDED"
echo "$RATE"
echo "NAV_DLL_ACT was ${OLD_DLL:-?} before the flight and ${NOW_DLL:-?} when PX4 was stopped"
echo "Gazebo server at the end of the hover: ${CPU:-?}% of one processor thread averaged since it started, $(( ${RSS:-0} / 1024 )) MB"
