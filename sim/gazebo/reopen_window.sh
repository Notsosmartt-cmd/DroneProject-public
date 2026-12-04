#!/usr/bin/env bash
# Close the Gazebo window and open a fresh one on the simulation that is already running (server, PX4 and
# QGroundControl keep running), with the chase camera.
#
# The window draws on the AMD card through a Mesa without the d3d12 leak (mesa_env.sh: the local Mesa 26.2.8 build,
# else the patched copy of Ubuntu's). With Ubuntu's own Mesa 25.2.8 it leaks (Mesa issue 16690): about 0.9 GB a
# minute on the NVIDIA card while flying by hand on 2026-12-03.
#
#   bash sim/gazebo/reopen_window.sh               # AMD card, Mesa chosen by mesa_env.sh
#   bash sim/gazebo/reopen_window.sh --gpu NVIDIA  # the card whose name contains NVIDIA
#   bash sim/gazebo/reopen_window.sh --software    # software drawing (Ubuntu's llvmpipe): no leak, about 11 fps
#   bash sim/gazebo/reopen_window.sh --patched-mesa  # force the patched copy (~/mesa-cmdsig-fix)
#   bash sim/gazebo/reopen_window.sh --ubuntu-mesa   # force Ubuntu's Mesa (leaks; for comparison)
# WINDOW_PRELOAD=<library> preloads a library into the window only (e.g. tools/leaktrace).
set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
PX4_DIR=${PX4_DIR:-$HOME/PX4-Autopilot}
BUILD=$PX4_DIR/build/px4_sitl_default

export GZ_PARTITION=${GZ_PARTITION:-px4sim}
export GZ_SIM_RESOURCE_PATH=${GZ_SIM_RESOURCE_PATH:-} GZ_SIM_SYSTEM_PLUGIN_PATH=${GZ_SIM_SYSTEM_PLUGIN_PATH:-}
# shellcheck disable=SC1091
. "$BUILD/rootfs/gz_env.sh"
export GZ_SIM_RESOURCE_PATH="$HERE/models:$GZ_SIM_RESOURCE_PATH"
# shellcheck disable=SC1091
. "$HERE/mesa_env.sh"

GPU_NAME=AMD
SOFTWARE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --software) SOFTWARE=1 ;;
    --gpu) GPU_NAME=${2:?--gpu needs part of the card name, e.g. AMD or NVIDIA}; shift ;;
    --patched-mesa)
      ls "$HOME"/mesa-cmdsig-fix/libgallium-*.so > /dev/null 2>&1 \
        || { echo "No patched Mesa: run bash $HERE/patch_mesa_cmdsig.sh first." >&2; exit 1; }
      MESA_GPU_ENV=("LD_LIBRARY_PATH=$HOME/mesa-cmdsig-fix${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}")
      MESA_LABEL="Ubuntu's Mesa with the command-signature patch" ;;
    --ubuntu-mesa) MESA_GPU_ENV=(); MESA_LABEL="Ubuntu's Mesa (leaks on a card)" ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
if [ "$SOFTWARE" = 1 ]; then
  export GALLIUM_DRIVER=llvmpipe LIBGL_ALWAYS_SOFTWARE=1
  MESA_GPU_ENV=(); MESA_LABEL="software drawing (Ubuntu's llvmpipe)"
else
  # Mesa's d3d12 driver picks the Windows graphics adapter whose name contains this text
  export GALLIUM_DRIVER=d3d12 MESA_D3D12_DEFAULT_ADAPTER_NAME=$GPU_NAME
fi

gz topic -l 2>/dev/null | grep -q "^/world/.*/clock" || { echo "No simulation is running on partition $GZ_PARTITION." >&2; exit 1; }

old=$(pgrep -f "gz sim -g" || true)
if [ -n "$old" ]; then
  kill $old 2>/dev/null || true
  for _ in $(seq 1 10); do  # a window drawing on the AMD card once ignored the polite request (2026-12-03)
    sleep 0.5
    alive=$(ps -o pid= -p "$(echo $old | tr ' ' ',')" 2>/dev/null || true)
    [ -z "$alive" ] && break
  done
  [ -n "${alive:-}" ] && kill -9 $alive 2>/dev/null || true
  echo "Closed the old window."
  sleep 1
fi
env "${MESA_GPU_ENV[@]}" LD_PRELOAD="${WINDOW_PRELOAD:-}" nohup gz sim -g > /tmp/run_sim_gui.log 2>&1 &
echo "Opened a new window (${SOFTWARE/1/software}${SOFTWARE/0/card $GPU_NAME}; $MESA_LABEL), pid $!."
sleep 8  # let the window load before pointing its camera
bash "$HERE/chase_cam.sh"
