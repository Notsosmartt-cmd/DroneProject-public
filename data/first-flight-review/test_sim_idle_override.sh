#!/usr/bin/env bash
# PX4 SITL only: observe the idle-current override, with no actuator test or arming.
set -uo pipefail
cd /mnt/g/DroneProject || exit 1
export GZ_PARTITION=px4sim
PX4="$HOME/PX4-Autopilot/build/px4_sitl_default/bin"
LOG="$HOME/node_logs/sim_idle_current_override.log"
OUT=/mnt/g/DroneProject/data/first-flight-review/sim-idle-current-override.txt
exec > >(tee "$OUT") 2>&1
pgrep -x px4 >/dev/null && { echo 'Another PX4 simulation is running'; exit 1; }
bash sim/gazebo/run_sim.sh --world scene_grass_trees --model qav250 --headless --no-qgc > "$LOG" 2>&1 &
sim_pid=$!
cleanup() {
  if [ -n "${OLD_OVERRIDE:-}" ]; then
    "$PX4/px4-param" set BAT1_I_OVERWRITE "$OLD_OVERRIDE"
    "$PX4/px4-param" save
    sleep 2
    echo 'SITL parameter after restoration:'
    "$PX4/px4-param" show BAT1_I_OVERWRITE
  fi
  bash sim/gazebo/stop_sim.sh >/dev/null 2>&1 || true
}
trap cleanup EXIT
for _ in $(seq 1 150); do
  grep -q 'Startup script returned successfully' "$LOG" && break
  kill -0 "$sim_pid" 2>/dev/null || { echo 'Simulator stopped during startup'; exit 1; }
  sleep 1
done
grep -q 'Startup script returned successfully' "$LOG" || { echo 'Startup timeout'; exit 1; }
OLD_OVERRIDE=$("$PX4/px4-param" show BAT1_I_OVERWRITE | awk '/ : /{print $NF; exit}')
[ -n "$OLD_OVERRIDE" ] || { echo 'Could not read override'; exit 1; }
echo 'Initial simulator setting:'
"$PX4/px4-param" show BAT1_I_OVERWRITE
echo 'Initial simulated battery sample:'
"$PX4/px4-listener" battery_status 1 | head -20
echo 'Setting 0.20 A in simulation only:'
"$PX4/px4-param" set BAT1_I_OVERWRITE 0.2
sleep 3
echo 'Simulated battery sample with override:'
"$PX4/px4-listener" battery_status 1 | head -20
