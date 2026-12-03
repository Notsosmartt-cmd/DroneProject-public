#!/usr/bin/env bash
# Start the project simulation: Gazebo with sim/gazebo/worlds/shirt_lawn.sdf, then PX4 SITL with the camera quad.
#
#   bash sim/gazebo/run_sim.sh [--headless] [--world NAME] [--model gz_x500_mono_cam]
#
# What it sets up (findings from SIM_PLAN phases 1-3, see docs/SIM_SETUP.md):
#   - Gazebo draws on the RTX card (GALLIUM_DRIVER=d3d12), on its own message partition (GZ_PARTITION);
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

while [ $# -gt 0 ]; do
  case "$1" in
    --headless) HEADLESS_RUN=1 ;;
    --world) WORLD=$2; shift ;;
    --model) MODEL=$2; shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

[ -x "$BUILD/bin/px4" ] || { echo "PX4 SITL is not built: cd $PX4_DIR && make px4_sitl_default" >&2; exit 1; }
[ -f "$HERE/models/actor_blue/meshes/walk.dae" ] || python3 -I "$HERE/make_world.py"
[ -f "$HERE/worlds/$WORLD.sdf" ] || { echo "no world file $HERE/worlds/$WORLD.sdf" >&2; exit 1; }

export GALLIUM_DRIVER=d3d12
export MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA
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

echo "Starting Gazebo with $WORLD"
gz sim --verbose=1 -r -s "$HERE/worlds/$WORLD.sdf" &
for _ in $(seq 1 60); do
  gz topic -l 2>/dev/null | grep -q "^/world/$WORLD/clock" && break
  sleep 1
done
# The window starts once the world runs: started together, it aborted once on 2026-12-03.
[ "$HEADLESS_RUN" = 1 ] || gz sim -g > /tmp/run_sim_gui.log 2>&1 &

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

cd "$PX4_DIR"
exec make px4_sitl "$MODEL"
