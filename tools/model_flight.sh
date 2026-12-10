#!/usr/bin/env bash
# Check a simulated vehicle model: take-off, hover, a square and landing in one world, scored from PX4's log
# (docs/SIM_PLAN.md phase 10 step 4). Run in WSL:
#
#   bash tools/model_flight.sh <world> [model, default gz_x500_mono_cam] [hover seconds, default 30] [run_sim.sh options]
#   e.g. bash tools/model_flight.sh scene_grass_trees qav250 30 --no-qgc
#
# Starts the simulation with sim/gazebo/run_sim.sh --headless (the server draws on the graphics card), refuses to run
# while another simulation is up, flies tools/model_flight.py (5 m, a 5 m square), stops the simulation.
# Output: the flight script's summary; the full simulator log is ~/node_logs/model_<model>_<world>.log.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
WORLD=${1:?world, e.g. scene_grass_trees}
MODEL=${2:-gz_x500_mono_cam}
HOVER=${3:-30}
shift; shift 2>/dev/null; shift 2>/dev/null
case "$MODEL" in qav250|gz_qav250) MODEL=gz_qav250 ;; esac
DRONE=${MODEL#gz_}_0
LOG=$HOME/node_logs/model_${MODEL#gz_}_${WORLD}.log
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
mkdir -p "$HOME/node_logs"

if pgrep -x px4 > /dev/null || gz topic -l 2>/dev/null | grep -q "^/world/.*/clock"; then
  echo "a simulation is already running on partition $GZ_PARTITION; not starting another" >&2
  exit 1
fi
bash "$REPO/sim/gazebo/run_sim.sh" --world "$WORLD" --model "$MODEL" --headless "$@" > "$LOG" 2>&1 &
START=$(date +%s)
# ready = started with a home position ("Ready for takeoff" only comes once a ground station is connected)
up() { grep -q "Startup script returned successfully" "$LOG" && grep -q "home set" "$LOG"; }
for _ in $(seq 1 240); do up && break; sleep 1; done
sleep 3
if ! up; then
  echo "PX4 had not started with a home position after 240 s; see $LOG" >&2
  bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null
  exit 1
fi
echo "world $WORLD, model $MODEL ($DRONE), PX4 up with a home position after $(( $(date +%s) - START )) s"
python3 "$REPO/tools/model_flight.py" --world "$WORLD" --drone "$DRONE" --hover "$HOVER"
bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1
pgrep -x px4 > /dev/null && echo "px4 still running" || echo "simulation stopped"
