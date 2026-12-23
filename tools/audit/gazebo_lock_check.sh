#!/usr/bin/env bash
# Gazebo check of the per-second lock rule (vision track step 1; audit finding 44): the phase 6 colour set and the follow
# set, with the rule passed as node overrides (the default in sim.conf stays the per-frame rule). Own build folder
# (~/build/shirt_node_lock), card drawing, no QGroundControl link. Refuses to start while another simulation runs.
#
#   bash tools/audit/gazebo_lock_check.sh                 (in WSL; the per-second rule)
#   bash tools/audit/gazebo_lock_check.sh LABEL KEY=VALUE ...   (another rule; logs under lock_LABEL_*)
#   e.g. LABEL psx with the per-second rule plus crossing_doubt=1, LABEL pfx with crossing_doubt=1 alone
#
# Logs: ~/node_logs/lock_ps_vision_<stamp>/ and ~/node_logs/lock_ps_follow_<stamp>/; tables from score_vision.py and
# score_follow.py at the end of each set.
set -u
REPO=${DRONE_REPO:-/mnt/g/DroneProject}
B=$HOME/build/shirt_node_lock
LABEL=${1:-ps}
[ $# -gt 0 ] && shift
RULE="${*:-evidence_mode=per_second evidence_rate_hz=4 evidence_cap=20 evidence_clip_neg=1.5 lock_drop_at=-6}"
echo "rule $LABEL: $RULE"
STAMP=$(date +%Y%m%d_%H%M)
if pgrep -x px4 >/dev/null || pgrep -f "gazebo/worlds/(shirt_|scene_)" >/dev/null; then
  echo "a simulation is already running; not starting"; exit 1
fi
mkdir -p "$B"
rm -f "$B/CMakeCache.txt"
cmake -S $REPO/node -B "$B" -DCMAKE_PREFIX_PATH="$HOME/opt/mavsdk/usr;$HOME/opt/ncnn" >/tmp/lock_cmake.log 2>&1 || { tail -20 /tmp/lock_cmake.log; exit 1; }
cmake --build "$B" -j8 2>&1 | grep -E "error|Built target shirt_node" | head -20
[ -x "$B/shirt_node" ] || { echo "no shirt_node built"; exit 1; }

run_set() {   # world, log dir, test command...
  local world=$1 logs=$2; shift 2
  bash $REPO/sim/gazebo/run_sim.sh --headless --no-qgc --world "$world" > /tmp/lock_sim_$world.log 2>&1 &
  for k in $(seq 1 120); do sleep 2; $HOME/PX4-Autopilot/build/px4_sitl_default/bin/px4-mavlink status > /dev/null 2>&1 && break; done
  sleep 25
  GZ_PARTITION=px4sim python3 -I $REPO/tools/truth_bridge.py --world "$world" > /tmp/lock_truth_$world.log 2>&1 &
  local bridge=$!
  sleep 5
  BUILD="$B" LOG_DIR="$logs" "$@"
  kill $bridge 2>/dev/null
  bash $REPO/sim/gazebo/stop_sim.sh > /dev/null 2>&1
  sleep 10
}

run_set shirt_turns "$HOME/node_logs/lock_${LABEL}_vision_$STAMP" bash $REPO/node/tests/vision_test.sh 10 125 identity=colour $RULE
run_set shirt_follow "$HOME/node_logs/lock_${LABEL}_follow_$STAMP" bash $REPO/node/tests/follow_test.sh 5 180 vision_min_period_s=0.13 vision_extra_delay_s=0.2 $RULE
echo "logs: $HOME/node_logs/lock_${LABEL}_vision_$STAMP $HOME/node_logs/lock_${LABEL}_follow_$STAMP"
