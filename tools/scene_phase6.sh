#!/usr/bin/env bash
# The phase 6 test (yaw tracking with the camera, detector, tracker, colour identity and lock-and-remember) in a Gazebo
# copy of a Blender scene, with the figures walking paths fitted to the scene's standable map (docs/SIM_PLAN.md
# phase 10A, step 6). Run in WSL:
#
#   BUILD=~/build/shirt_node_routes bash tools/scene_phase6.sh <scene> [runs, default 10] [seconds, default 125] [node key=value ...]
#   DRONE=qav250 bash tools/scene_phase6.sh ...   the QAV250 model (run_sim.sh --model qav250, SIM_PLAN phase 10 step 4)
#                                                 instead of the x500: its camera topic and camera offset go to the
#                                                 node and the truth bridge
#
# Builds sim/gazebo/worlds/scene_<scene>_figures.sdf if missing (make_world.py --layout <scene> --figure-paths
# standable), starts it (run_sim.sh --headless --no-qgc; the server draws on the graphics card), starts the truth
# bridge (trunks and crowns hide the figures in its truth), runs node/tests/vision_test.sh with the drone starting
# over the launch point facing the figures' arc, then lands and stops. Refuses to start while another simulation is up.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
SCENE=${1:?scene name, e.g. grass_trees}
RUNS=${2:-10}
SECS=${3:-125}
shift; shift 2>/dev/null; shift 2>/dev/null
WORLD=scene_${SCENE}_figures${LOOK:+_$LOOK}   # LOOK=light: the copy with brighter trunks and crowns (make_world.py --look light)
# PEOPLE=mpfb | mpfb_lookalike | mpfb_blue: MPFB people instead of the stock figures (make_world.py --people; SIM_SETUP.md,
# "Phase 10 step 7"); the world name gets _$PEOPLE
WORLD=$WORLD${PEOPLE:+_$PEOPLE}${TURN:+_turn$TURN}   # TURN=90: figures turn on the spot at most 90 deg/s (S4)
BUILD=${BUILD:-$HOME/build/shirt_node_routes}
BIN=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
OUT=$HOME/node_logs/phase6_${SCENE}${DRONE:+_$DRONE}_$(date +%Y%m%d_%H%M)
case "${DRONE:-x500}" in
  qav250|gz_qav250)
    # camera 0.08 m forward, 0.01 m up from the body centre (sim/gazebo/models/qav250/model.sdf)
    MODEL_OPT=(--model gz_qav250); DRONE_NAME=qav250_0; export DRONE_CAM_OFFSET=0.08,0,0.01
    NODE_CAM=(camera_topic="/world/$WORLD/model/qav250_0/link/camera_link/sensor/camera/image" camera_above_body_m=0.01) ;;
  *) MODEL_OPT=(); DRONE_NAME=x500_mono_cam_0; NODE_CAM=() ;;
esac
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
mkdir -p "$OUT"

if pgrep -x px4 > /dev/null || gz topic -l 2>/dev/null | grep -q "^/world/.*/clock"; then
  echo "a simulation is already running on partition $GZ_PARTITION; not starting another" >&2
  exit 1
fi
[ -f "$REPO/sim/gazebo/worlds/$WORLD.sdf" ] || python3 -I "$REPO/sim/gazebo/make_world.py" --layout "$SCENE" --figure-paths standable ${LOOK:+--look $LOOK} ${PEOPLE:+--people $PEOPLE} ${TURN:+--turn-rate $TURN}
HEADING=$(python3 -I -c "import json,sys; print(json.load(open(sys.argv[1]))['figure_paths']['drone_start_heading_deg_px4'])" \
  "$REPO/sim/gazebo/worlds/$WORLD.json")

bash "$REPO/sim/gazebo/run_sim.sh" --world "$WORLD" --headless --no-qgc "${MODEL_OPT[@]}" > "$OUT/sim.log" 2>&1 &
up() { grep -q "Startup script returned successfully" "$OUT/sim.log" && grep -q "home set" "$OUT/sim.log"; }
for _ in $(seq 1 240); do up && break; sleep 1; done
sleep 3
if ! up; then
  echo "PX4 had not started with a home position after 240 s; see $OUT/sim.log" >&2
  bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null
  exit 1
fi
python3 -I "$REPO/tools/truth_bridge.py" --world "$WORLD" --drone "$DRONE_NAME" --quiet > "$OUT/bridge.log" 2>&1 &
BRIDGE=$!
if [ -n "${FLIGHT_LOG:-}" ]; then
  # FLIGHT_LOG=path.json: log the flight frame by frame (drone pose, figure positions) for playback in Blender
  # (tools/flight_log.py; sim/shirt_render/env_video.py --flight), from take-off until the runs end
  python3 -I "$REPO/tools/flight_log.py" "$WORLD" "$FLIGHT_LOG" --fps "${FLIGHT_FPS:-15}" --drone "$DRONE_NAME" > "$OUT/flight_log.txt" 2>&1 &
  FLOG=$!
fi
sleep 2
python3 -I "$REPO/tools/gz_rate.py" "$WORLD" 10 "$DRONE_NAME" | tee "$OUT/summary.txt"
# the shared flight profile (sim/flight_profile.json): its camera and hover height; with MPFB people, the figure's height
# shellcheck disable=SC2207
PROFILE_ARGS=($(python3 -I "$REPO/tools/flight_profile.py" --node-args track ${PEOPLE:+--figure mpfb}))
# no identity here: the node's config file holds the adopted stack (problem P6, 2026-12-11); a set that wants the colour
# check passes identity=colour
COMMON=(world="$WORLD" start_at_home=true start_yaw_deg="$HEADING" "${PROFILE_ARGS[@]}" "${NODE_CAM[@]}")
if [ "${VIDEO_RUN1:-0}" = 1 ]; then
  # VIDEO_RUN1=1: run 1 records the frames the detector gets (record_video, for tools/overlay_run.py); then the rest,
  # and one score table over all of them
  mkdir -p "$OUT/run1"
  LOG_DIR=$OUT/run1 BUILD=$BUILD bash "$REPO/node/tests/vision_test.sh" 1 "$SECS" "${COMMON[@]}" \
    record_video="$OUT/run1/run1.avi" "$@" 2>&1 | tee -a "$OUT/summary.txt"
  LOG_DIR=$OUT BUILD=$BUILD bash "$REPO/node/tests/vision_test.sh" $((RUNS - 1)) "$SECS" "${COMMON[@]}" "$@" 2>&1 | tee -a "$OUT/summary.txt"
  echo "all $RUNS runs:" | tee -a "$OUT/summary.txt"
  python3 -I "$REPO/tools/score_vision.py" --min-s $((SECS - 5)) $(cat "$OUT/run1/vision_runs.txt" "$OUT/vision_runs.txt") 2>&1 | tee -a "$OUT/summary.txt"
else
  LOG_DIR=$OUT BUILD=$BUILD bash "$REPO/node/tests/vision_test.sh" "$RUNS" "$SECS" "${COMMON[@]}" "$@" 2>&1 | tee -a "$OUT/summary.txt"
fi
python3 -I "$REPO/tools/gz_rate.py" "$WORLD" 10 "$DRONE_NAME" | tee -a "$OUT/summary.txt"
kill "$BRIDGE" 2>/dev/null
if [ -n "${FLOG:-}" ]; then kill -TERM "$FLOG" 2>/dev/null; wait "$FLOG" 2>/dev/null; cat "$OUT/flight_log.txt"; fi
"$BIN/px4-commander" land > /dev/null 2>&1
for _ in $(seq 1 60); do
  "$BIN/px4-listener" vehicle_status -n 1 2>/dev/null | grep -q "arming_state: 1" && break
  sleep 1
done
bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1
echo "logs in $OUT"
