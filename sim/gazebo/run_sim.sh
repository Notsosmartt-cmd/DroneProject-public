#!/usr/bin/env bash
# Start the project simulation: Gazebo with sim/gazebo/worlds/shirt_lawn.sdf, then PX4 SITL with the camera quad.
#
#   bash sim/gazebo/run_sim.sh [--headless] [--server-gpu|--server-software] [--gpu AMD|NVIDIA] [--world NAME] [--model gz_x500_mono_cam] [--pi-host ADDRESS]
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
#   - parameters from sim/gazebo/params/sitl.params, passed as PX4_PARAM_<name> variables;
#   - a MAVLink link to QGroundControl on Windows (UDP 14550 on the WSL gateway address).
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

while [ $# -gt 0 ]; do
  case "$1" in
    --headless) HEADLESS_RUN=1 ;;
    --server-gpu) SERVER_GPU=1 ;;
    --server-software) SERVER_GPU=0 ;;
    --gpu) GPU_NAME=$2; shift ;;
    --world) WORLD=$2; shift ;;
    --pi-host) PI_HOST=$2; shift ;;
    --model) MODEL=$2; shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

[ -x "$BUILD/bin/px4" ] || { echo "PX4 SITL is not built: cd $PX4_DIR && make px4_sitl_default" >&2; exit 1; }
[ -f "$HERE/models/actor_blue/meshes/walk.dae" ] || python3 -I "$HERE/make_world.py"
[ -f "$HERE/worlds/$WORLD.sdf" ] || { echo "no world file $HERE/worlds/$WORLD.sdf" >&2; exit 1; }

export GALLIUM_DRIVER=d3d12
export MESA_D3D12_DEFAULT_ADAPTER_NAME=$GPU_NAME  # Mesa picks the Windows adapter whose name contains this
export GZ_PARTITION=${GZ_PARTITION:-px4sim}

# PX4's Gazebo settings (model, plugin and server-config paths), plus the project's own models
export GZ_SIM_RESOURCE_PATH=${GZ_SIM_RESOURCE_PATH:-} GZ_SIM_SYSTEM_PLUGIN_PATH=${GZ_SIM_SYSTEM_PLUGIN_PATH:-}
# shellcheck disable=SC1091
. "$BUILD/rootfs/gz_env.sh"
export GZ_SIM_RESOURCE_PATH="$HERE/models:$GZ_SIM_RESOURCE_PATH"
export PX4_GZ_WORLDS="$HERE/worlds"
export PX4_GZ_WORLD=$WORLD
export PX4_GZ_STANDALONE=1

# Simulation parameters
while read -r name value _; do
  case "$name" in ''|\#*) continue ;; esac
  export "PX4_PARAM_$name=$value"
done < "$HERE/params/sitl.params"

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

if [ "$SERVER_GPU" = 1 ]; then
  echo "Starting Gazebo with $WORLD (server drawing on the $GPU_NAME card; $MESA_LABEL)"
  env "${MESA_GPU_ENV[@]}" gz sim --verbose=1 -r -s "$HERE/worlds/$WORLD.sdf" &
else
  echo "Starting Gazebo with $WORLD (server drawing in software)"
  GALLIUM_DRIVER=llvmpipe LIBGL_ALWAYS_SOFTWARE=1 gz sim --verbose=1 -r -s "$HERE/worlds/$WORLD.sdf" &
fi
for _ in $(seq 1 60); do
  gz topic -l 2>/dev/null | grep -q "^/world/$WORLD/clock" && break
  sleep 1
done
# The window starts once the world runs: started together, it aborted once on 2026-12-03.
if [ "$HEADLESS_RUN" != 1 ]; then
  echo "Gazebo window on the $GPU_NAME card; $MESA_LABEL"
  env "${MESA_GPU_ENV[@]}" gz sim -g > /tmp/run_sim_gui.log 2>&1 &
fi
# Chase camera: the window's view follows behind the drone once both exist (sim/gazebo/chase_cam.sh).
[ "$HEADLESS_RUN" = 1 ] || CHASE_MODEL="${MODEL#gz_}_0" bash "$HERE/chase_cam.sh" --wait > /tmp/run_sim_chase.log 2>&1 &

# QGroundControl link once PX4 is up (the WSL gateway is the Windows host as WSL sees it)
(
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

cd "$PX4_DIR"
if [ ! -t 0 ]; then
  # Started without a terminal (a script or background job): PX4's shell would read end-of-file in a loop and
  # write its prompt endlessly (150 MB of log in seconds, seen 2026-12-03). Give it an input that never ends.
  exec make px4_sitl "$MODEL" < <(tail -f /dev/null)
fi
exec make px4_sitl "$MODEL"
