#!/usr/bin/env bash
# SIM_PLAN phase 5 faults: the truth bridge hides, jumps or adds noise to the target; the node must stay safe.
#
#   bash node/tests/fault_test.sh        (simulation running; stop any other truth bridge first)
#
# 1. hide 0.5 s at 20 s, 2 s at 40 s, 5 s at 60 s: expect lost -> tracking, holding -> tracking, then stopped and Hold
# 2. noise 10 px (1 sigma) all run and a 200 px jump for 1 s at 20 s: expect tracking throughout, back in the band
# 3. boxes in the world hide the target (occlusion on): record what the hiding box does to tracking
set -u
BUILD=${BUILD:-$HOME/build/shirt_node}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
export GZ_PARTITION=${GZ_PARTITION:-px4sim}

run_case() {  # name, node run seconds, bridge args...
  local name=$1 secs=$2
  shift 2
  python3 -I "$REPO/tools/truth_bridge.py" --quiet "$@" > "/tmp/fault_bridge_$name.txt" 2>&1 &
  local bpid=$!
  sleep 1
  timeout $((secs + 60)) "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=udp run_s="$secs" > "/tmp/fault_node_$name.txt" 2>&1
  kill "$bpid" 2>/dev/null; wait "$bpid" 2>/dev/null
  echo "=== $name ($*)"
  grep -E "state |run time|Hold|PX4 mode" "/tmp/fault_node_$name.txt" | sed 's/^/  /'
  grep -o "/tmp/node_logs/run_[0-9_]*\.csv" "/tmp/fault_node_$name.txt" | head -1 > "/tmp/fault_csv_$name.txt"
  sleep 2
}

run_case hide 80 --no-occlusion --hide 20:0.5,40:2,60:5
run_case noise_jump 60 --no-occlusion --noise 10 --jump 20:1 --jump-px 200
run_case occlusion 90
for n in noise_jump occlusion; do
  python3 -I "$REPO/tools/score_runs.py" --min-s 0 "$(cat /tmp/fault_csv_$n.txt)" | sed "s/^/  [$n] /"
done
