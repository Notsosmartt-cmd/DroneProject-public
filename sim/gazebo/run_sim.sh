#!/usr/bin/env bash
# Start the project simulation: Gazebo with sim/gazebo/worlds/shirt_lawn.sdf, then PX4 SITL with the camera quad.
#
#   bash sim/gazebo/run_sim.sh [--headless] [--server-gpu|--server-software] [--gpu AMD|NVIDIA] [--world NAME] [--model gz_x500_mono_cam|qav250] [--variant NAME] [--camera profile|stock] [--pi-host ADDRESS] [--no-qgc]
#
# What it sets up (findings from SIM_PLAN phases 1-5, see docs/SIM_SETUP.md):
#   - the Gazebo server (physics and the drone's camera) and the window both draw on the AMD RX 6700 XT
#     (GALLIUM_DRIVER=d3d12; --gpu NVIDIA picks the RTX card) through a Mesa without the d3d12 leak: the local
#     Mesa 26.2.8 build in ~/opt (build_mesa.sh), else the patched copy (patch_mesa_cmdsig.sh); see mesa_env.sh.
#     Ubuntu's Mesa 25.2.8 leaks on a card (Mesa issue 16690, fixed in 26.2.7), so without either the server
#     draws in software (llvmpipe, about 6.4 CPU threads). --server-software forces software;
#     Gazebo runs on its own message partition (GZ_PARTITION);
#   - the window's view follows behind the drone (chase_cam.sh);
#   - Gazebo is started here with the project world, and PX4 attaches to it (PX4_GZ_STANDALONE=1),
#     because PX4's own launcher only looks in its own worlds folder;
#   - parameters from sim/gazebo/params/sitl.params, passed as PX4_PARAM_<name> variables, then the vehicle's own
#     (params/x500.params, the stock values, or params/qav250.params);
#   - --model qav250: the project's QAV250 model (sim/gazebo/models/qav250, estimated values, SIM_PLAN phase 10 step 4)
#     instead of PX4's x500 (2 kg, 500 mm). PX4 starts with the x500 camera airframe (4010) and the QAV250's rotor
#     geometry, motor range and hover throttle from params/qav250.params, without changing the PX4 tree. Drone name in
#     Gazebo: qav250_0 (camera topic /world/<world>/model/qav250_0/link/camera_link/sensor/camera/image);
#   - --variant NAME: another build of the QAV250 from sim/gazebo/variants/NAME (its qav250/model.sdf, and px4.params loaded
#     last), e.g. qav250_logs, fitted to the flight logs (wiki problem S7). SIM_VOLTS=11.0 sets its motor range for that
#     pack voltage; tools/flight_model/voltage.py moves it in flight;
#   - the drone's camera is the shared flight profile's (sim/flight_profile.json: the AI Camera's 66.3-degree lens,
#     tilted down): sim/gazebo/camera_models/mono_cam, written by tools/flight_profile.py --sync, goes first on the
#     model path and takes the place of PX4's mono_cam in both drones, under the same model and topic names.
#     --camera stock leaves it out (PX4's own camera: 99.7 degrees, level; every run before 2026-12-09 21:00);
#   - a MAVLink link to QGroundControl on Windows (UDP 14550 on the WSL gateway address); --no-qgc leaves it out, so
#     long test sets do not have QGroundControl announcing every arm and mode change aloud.
# Stop with Ctrl-C in the PX4 shell, then bash sim/gazebo/stop_sim.sh to close Gazebo.
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PX4_DIR=${PX4_DIR:-$HOME/PX4-Autopilot}
BUILD=$PX4_DIR/build/px4_sitl_default
WORLD=shirt_lawn
MODEL=gz_x500_mono_cam
HEADLESS_RUN=0
SERVER_GPU=auto
GPU_NAME=AMD
PI_HOST=
QGC_LINK=1
VARIANT=
CAMERA=${SIM_CAMERA:-profile}   # SIM_CAMERA=profile_noisy for the camera with sensor noise (problem S14)

while [ $# -gt 0 ]; do
  case "$1" in
    --headless) HEADLESS_RUN=1 ;;
    --server-gpu) SERVER_GPU=1 ;;
    --server-software) SERVER_GPU=0 ;;
    --gpu) GPU_NAME=$2; shift ;;
    --world) WORLD=$2; shift ;;
    --pi-host) PI_HOST=$2; shift ;;
    --model) MODEL=$2; shift ;;
    --variant) VARIANT=$2; MODEL=gz_qav250; shift ;;
    --camera) CAMERA=$2; shift ;;
    --no-qgc) QGC_LINK=0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
case "$MODEL" in qav250|gz_qav250) MODEL=gz_qav250 ;; esac

[ -x "$BUILD/bin/px4" ] || { echo "PX4 SITL is not built: cd $PX4_DIR && make px4_sitl_default" >&2; exit 1; }
[ -f "$HERE/models/actor_blue/meshes/walk.dae" ] || python3 -I "$HERE/make_world.py"
# A copy of a Blender scene (--world scene_<name>, SIM_PLAN phase 10A) is built from that scene's layout.json if missing
case "$WORLD" in scene_*) [ -f "$HERE/worlds/$WORLD.sdf" ] || python3 -I "$HERE/make_world.py" --layout "${WORLD#scene_}" ;; esac
[ -f "$HERE/worlds/$WORLD.sdf" ] || { echo "no world file $HERE/worlds/$WORLD.sdf" >&2; exit 1; }

export GALLIUM_DRIVER=d3d12
export MESA_D3D12_DEFAULT_ADAPTER_NAME=$GPU_NAME  # Mesa picks the Windows adapter whose name contains this
export GZ_PARTITION=${GZ_PARTITION:-px4sim}

# PX4's Gazebo settings (model, plugin and server-config paths), plus the project's own models
export GZ_SIM_RESOURCE_PATH=${GZ_SIM_RESOURCE_PATH:-} GZ_SIM_SYSTEM_PLUGIN_PATH=${GZ_SIM_SYSTEM_PLUGIN_PATH:-}
# shellcheck disable=SC1091
. "$BUILD/rootfs/gz_env.sh"
# SIM_SERVER_CONFIG: another list of Gazebo systems, e.g. PX4's with wind added (tools/one_button/takeoff_case.py)
[ -z "${SIM_SERVER_CONFIG:-}" ] || export GZ_SIM_SERVER_CONFIG_PATH=$SIM_SERVER_CONFIG
export GZ_SIM_RESOURCE_PATH="$HERE/models:$GZ_SIM_RESOURCE_PATH"
sync_camera() {
  [ -n "${PX4_ISOLATED_WORKDIR:-}" ] || python3 -I "$HERE/../../tools/flight_profile.py" --sync > /dev/null
}
case "$CAMERA" in
  profile)
    sync_camera
    export GZ_SIM_RESOURCE_PATH="$HERE/camera_models:$GZ_SIM_RESOURCE_PATH"
    echo "Drone camera: the flight profile's ($(python3 -I "$HERE/../../tools/flight_profile.py" --show | sed -n 2p | sed 's/^ *//'))" ;;
  asbuilt)
    # the camera as it is mounted on the drone, its picture turned upright (problem S15); set DRONE_CAM=asbuilt for the tools
    sync_camera
    export GZ_SIM_RESOURCE_PATH="$HERE/camera_models_asbuilt:$GZ_SIM_RESOURCE_PATH"
    echo "Drone camera: as mounted on the drone ($(grep -o "across.*down" "$HERE/camera_models_asbuilt/mono_cam/model.sdf" | head -1))" ;;
  profile_noisy)
    # the profile's camera with Gazebo's Gaussian sensor noise, CAM_NOISE (0-1 of full scale; default 0.012, about 3 of
    # 255 levels, the middle of the renders' 0.5-10) (problem S14, 2026-12-11)
    python3 -I "$HERE/../../tools/flight_profile.py" --sync > /dev/null
    mkdir -p "$HERE/camera_models_noisy/mono_cam"
    sed "s#<update_rate>30</update_rate>#<update_rate>30</update_rate>\n        <noise><type>gaussian</type><mean>0</mean><stddev>${CAM_NOISE:-0.012}</stddev></noise>#" \
      "$HERE/camera_models/mono_cam/model.sdf" > "$HERE/camera_models_noisy/mono_cam/model.sdf"
    cp "$HERE/camera_models/mono_cam/model.config" "$HERE/camera_models_noisy/mono_cam/" 2>/dev/null || true
    export GZ_SIM_RESOURCE_PATH="$HERE/camera_models_noisy:$GZ_SIM_RESOURCE_PATH"
    echo "Drone camera: the flight profile's, with Gaussian noise ${CAM_NOISE:-0.012}" ;;
  stock) echo "Drone camera: PX4's own mono_cam (99.7 degrees, level); set DRONE_CAM=stock for the truth tools and camera_fx=539.94 camera_pitch_deg=0 for the node" ;;
  *) echo "--camera takes profile, asbuilt, profile_noisy or stock" >&2; exit 2 ;;
esac
export PX4_GZ_WORLDS="$HERE/worlds"
export PX4_GZ_WORLD=$WORLD
export PX4_GZ_STANDALONE=1

if [ -n "${PX4_ISOLATED_WORKDIR:-}" ]; then
  [ "$MODEL" = gz_x500_mono_cam ] || { echo "Isolated startup requires the x500 camera model" >&2; exit 2; }
  [ "$HEADLESS_RUN:$QGC_LINK:$PI_HOST" = "1:0:" ] || { echo "Isolated startup requires headless mode and local links" >&2; exit 2; }
  mkdir "$PX4_ISOLATED_WORKDIR"
fi

# Simulation parameters, then the vehicle's (applied in this order, so the vehicle file wins)
load_params() {
  while read -r name value _; do
    case "$name" in ''|\#*) continue ;; esac
    export "PX4_PARAM_$name=$value"
  done < "$1"
}
load_params "$HERE/params/sitl.params"
case "$MODEL" in
  gz_qav250) load_params "$HERE/params/qav250.params" ;;
  gz_x500*) load_params "$HERE/params/x500.params" ;;
esac
MODELS=$HERE/models
if [ -n "$VARIANT" ]; then
  MODELS=$HERE/variants/$VARIANT
  [ -f "$MODELS/qav250/model.sdf" ] || { echo "no variant $MODELS" >&2; exit 1; }
  load_params "$MODELS/px4.params"
  if [ -n "${SIM_VOLTS:-}" ]; then
    full=$(python3 -I "$HERE/../../tools/flight_model/voltage.py" --full-speed "$SIM_VOLTS" --variant "$VARIANT")
    for i in 1 2 3 4; do export "PX4_PARAM_SIM_GZ_EC_MAX$i=$full"; done
    echo "Drone: variant $VARIANT at $SIM_VOLTS V (full speed $full rad/s)"
  fi
fi
# SIM_PARAMS="NAME=VALUE ...": settings that win over every file above (a PX4_PARAM_ variable set by the caller does not:
# the files overwrite it)
for kv in ${SIM_PARAMS:-}; do export "PX4_PARAM_${kv%%=*}=${kv#*=}"; done

if gz topic -l 2>/dev/null | grep -q "^/world/.*/clock"; then
  echo "A Gazebo world is already running on partition $GZ_PARTITION; stop it first (bash $HERE/stop_sim.sh)." >&2
  exit 1
fi

# Which Mesa draws on the card (local Mesa 26.2.8 build, else the patched copy, else Ubuntu's): sim/gazebo/mesa_env.sh
# shellcheck disable=SC1091
. "$HERE/mesa_env.sh"
if [ "$SERVER_GPU" = auto ]; then
  if [ ${#MESA_GPU_ENV[@]} -gt 0 ]; then SERVER_GPU=1; else SERVER_GPU=0; fi
fi
seed_args=()
if [ -n "${GZ_SCENARIO_SEED:-}" ]; then seed_args=(--seed "$GZ_SCENARIO_SEED"); fi

if [ "$SERVER_GPU" = 1 ]; then
  echo "Starting Gazebo with $WORLD (server drawing on the $GPU_NAME card; $MESA_LABEL)"
  env "${MESA_GPU_ENV[@]}" gz sim --verbose=1 -r -s "${seed_args[@]}" "$HERE/worlds/$WORLD.sdf" &
else
  echo "Starting Gazebo with $WORLD (server drawing in software)"
  # Measured 2026-12-08: with the drone camera and the walking figures this runs at 0.69-0.79 of real time, and the
  # node's timers run on the real clock, so timed tests (hides against the 3 s stop) fail unfairly.
  echo "WARNING: software drawing runs slower than real time with the camera on; do not use it for timed tests" >&2
  GALLIUM_DRIVER=llvmpipe LIBGL_ALWAYS_SOFTWARE=1 gz sim --verbose=1 -r -s "${seed_args[@]}" "$HERE/worlds/$WORLD.sdf" &
fi
for _ in $(seq 1 60); do
  gz topic -l 2>/dev/null | grep -q "^/world/$WORLD/clock" && break
  sleep 1
done
# A variant whose pressure sensor publishes "baro_true" needs the relay between it and PX4, before PX4 starts (problem S27):
# BARO_ERROR=off (default), table or trace; BARO_ARGS for --seed, --trace, --csv
if [ -n "$VARIANT" ] && grep -q "<topic>baro_true</topic>" "$MODELS/qav250/model.sdf"; then
  # shellcheck disable=SC2086
  python3 "$HERE/baro_relay.py" --world "$WORLD" --mode "${BARO_ERROR:-off}" ${BARO_ARGS:-} &
  sleep 2
fi
# The window starts once the world runs: started together, it aborted once on 2026-12-03.
if [ "$HEADLESS_RUN" != 1 ]; then
  echo "Gazebo window on the $GPU_NAME card; $MESA_LABEL"
  env "${MESA_GPU_ENV[@]}" gz sim -g > /tmp/run_sim_gui.log 2>&1 &
fi
# Chase camera: the window's view follows behind the drone once both exist (sim/gazebo/chase_cam.sh).
[ "$HEADLESS_RUN" = 1 ] || CHASE_MODEL="${MODEL#gz_}_0" bash "$HERE/chase_cam.sh" --wait > /tmp/run_sim_chase.log 2>&1 &

# QGroundControl link once PX4 is up (the WSL gateway is the Windows host as WSL sees it)
[ "$QGC_LINK" = 1 ] && (
  GW=$(ip route show default | awk '{print $3}')
  for _ in $(seq 1 120); do
    sleep 2
    if "$BUILD/bin/px4-mavlink" status > /dev/null 2>&1; then
      sleep 3
      "$BUILD/bin/px4-mavlink" start -u 14557 -r 4000000 -t "$GW" -o 14550 > /dev/null 2>&1 \
        && echo "INFO  [run_sim] MAVLink link to QGroundControl at $GW:14550"
      break
    fi
  done
) &

# Phase 8: a second MAVLink link, aimed at the Pi, so the node running on the Pi (udpin://0.0.0.0:14540 there) talks
# to PX4 here. WSL reaches the Pi through Windows; the Pi's replies come back through the same mapping.
if [ -n "$PI_HOST" ]; then
  (
    for _ in $(seq 1 120); do
      sleep 2
      if "$BUILD/bin/px4-mavlink" status > /dev/null 2>&1; then
        sleep 3
        "$BUILD/bin/px4-mavlink" start -u 14558 -r 4000000 -m onboard -t "$PI_HOST" -o 14540 > /dev/null 2>&1           && echo "INFO  [run_sim] MAVLink link to the Pi at $PI_HOST:14540"
        break
      fi
    done
  ) &
fi

if [ -n "${PX4_ISOLATED_WORKDIR:-}" ]; then
  export PX4_SYS_AUTOSTART=4010 PX4_SIM_MODEL="$MODEL" GZ_IP=127.0.0.1
  exec "$BUILD/bin/px4" "$BUILD/etc" -w "$PX4_ISOLATED_WORKDIR" < <(tail -f /dev/null)
fi
if [ "$MODEL" = gz_qav250 ]; then
  # Not a PX4 make target: start PX4 the way its gz_<model> targets do (build/px4_sitl_default/rootfs, GZ_IP), with the
  # x500 camera airframe and the model spawned from this repo's models folder (px4-rc.gzsim reads PX4_GZ_MODELS).
  cd "$BUILD/rootfs"
  export PX4_SYS_AUTOSTART=4010 PX4_SIM_MODEL=gz_qav250 PX4_GZ_MODELS="$MODELS" GZ_IP=127.0.0.1
  if [ ! -t 0 ]; then exec "$BUILD/bin/px4" < <(tail -f /dev/null); fi
  exec "$BUILD/bin/px4"
fi

cd "$PX4_DIR"
if [ ! -t 0 ]; then
  # Started without a terminal (a script or background job): PX4's shell would read end-of-file in a loop and
  # write its prompt endlessly (150 MB of log in seconds, seen 2026-12-03). Give it an input that never ends.
  exec make px4_sitl "$MODEL" < <(tail -f /dev/null)
fi
exec make px4_sitl "$MODEL"
