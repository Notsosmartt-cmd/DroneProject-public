#!/usr/bin/env bash
# Fly planned routes in a Gazebo copy of a Blender scene with the node's route mode, record the true track and score
# each flight (docs/SIM_PLAN.md phase 10A, step 5). Run in WSL from anywhere:
#
#   BUILD=~/build/shirt_node_routes bash tools/route_flights.sh <scene> [first route, default 0] [last route, default 9] [node key=value ...]
#
# Routes: sim/environments/<scene>/routes/route_<k>.json (tools/plan_route.py). Starts the simulation with the project's
# start command (run_sim.sh --world scene_<scene> --headless --no-qgc; the server draws on the graphics card), so it
# refuses to run while another simulation is up. The node connects as the ground station, so PX4 arms without changing
# NAV_DLL_ACT. Each flight: the node takes off (first flight) or flies back over the take-off point, flies the route
# out and back, and asks for Hold at the end. After the last flight PX4 lands and the simulation is stopped.
# Output: ~/node_logs/routes_<scene>_<time>/ (node logs, tracks, scores, summary.txt).
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
SCENE=${1:?scene name, e.g. grass_trees}
FIRST=${2:-0}
LAST=${3:-9}
shift; shift 2>/dev/null; shift 2>/dev/null
EXTRA=("$@")
WORLD=scene_$SCENE
BUILD=${BUILD:-$HOME/build/shirt_node_routes}
BIN=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
OUT=$HOME/node_logs/routes_${SCENE}_$(date +%Y%m%d_%H%M)
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
mkdir -p "$OUT"

if pgrep -x px4 > /dev/null || gz topic -l 2>/dev/null | grep -q "^/world/.*/clock"; then
  echo "a simulation is already running on partition $GZ_PARTITION; not starting another" >&2
  exit 1
fi
[ -x "$BUILD/shirt_node" ] || { echo "no $BUILD/shirt_node" >&2; exit 1; }

bash "$REPO/sim/gazebo/run_sim.sh" --world "$WORLD" --headless --no-qgc > "$OUT/sim.log" 2>&1 &
START=$(date +%s)
# Without a ground station PX4 never prints "Ready for takeoff" (its preflight check wants one, NAV_DLL_ACT); the node
# connects as the ground station later. Wait for the start-up script and the home position instead.
up() { grep -q "Startup script returned successfully" "$OUT/sim.log" && grep -q "home set" "$OUT/sim.log"; }
for _ in $(seq 1 240); do up && break; sleep 1; done
sleep 3
if ! up; then
  echo "PX4 had not started with a home position after 240 s; see $OUT/sim.log" >&2
  bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null
  exit 1
fi
echo "PX4 up with a home position after $(( $(date +%s) - START )) s; $(grep -m1 'Starting Gazebo' "$OUT/sim.log")" | tee "$OUT/summary.txt"
python3 -I "$REPO/tools/gz_rate.py" "$WORLD" 10 | tee -a "$OUT/summary.txt"

for k in $(seq "$FIRST" "$LAST"); do
  ROUTE=$REPO/sim/environments/$SCENE/routes/route_$k.json
  [ -f "$ROUTE" ] || { echo "no $ROUTE" | tee -a "$OUT/summary.txt"; continue; }
  H=$(python3 -I -c "import json,sys; print(json.load(open(sys.argv[1]))['height_m'])" "$ROUTE")
  LEN=$(python3 -I -c "import json,sys; print(json.load(open(sys.argv[1]))['length_m'])" "$ROUTE")
  LIMIT=$(awk -v l="$LEN" 'BEGIN {printf "%d", l / 0.5 + 120}')    # generous: half the route speed, plus start-up
  python3 -I "$REPO/tools/score_route.py" record "$WORLD" "$OUT/track_$k.csv" > "$OUT/record_$k.log" 2>&1 &
  REC=$!
  sleep 1
  timeout "$LIMIT" "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=route route_file="$ROUTE" component=groundstation \
    takeoff_alt_m="$H" hold_alt_m="$H" start_at_home=true log_dir="$OUT/node_$k" "${EXTRA[@]}" > "$OUT/node_$k.log" 2>&1
  CODE=$?
  sleep 2
  kill -TERM "$REC" 2>/dev/null; wait "$REC" 2>/dev/null
  python3 -I "$REPO/tools/score_route.py" score "$SCENE" "$ROUTE" "$OUT/track_$k.csv" --json "$OUT/score_$k.json" > /dev/null
  echo "route $k: node exit $CODE; $(grep -m1 'route complete' "$OUT/node_$k.log" | sed 's/^ *//')" | tee -a "$OUT/summary.txt"
  python3 -I -c "import json,sys; r=json.load(open(sys.argv[1])); print('  ', {k: r.get(k) for k in ('passed','nearest_approach_m','contacts','time_sim_s','time_wall_s','track_error_95_m','track_error_max_m','speed_max_m_s','height_error_max_m')})" "$OUT/score_$k.json" | tee -a "$OUT/summary.txt"
done

"$BIN/px4-commander" land > /dev/null 2>&1
for _ in $(seq 1 60); do
  "$BIN/px4-listener" vehicle_status -n 1 2>/dev/null | grep -q "arming_state: 1" && break
  sleep 1
done
bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1
python3 -I "$REPO/tools/score_route.py" summary "$OUT"/score_*.json | tee -a "$OUT/summary.txt"
echo "logs in $OUT"
