#!/usr/bin/env bash
# Site world check (docs/SIM_PLAN.md phase 10, steps 1-2): start PX4 in the site world, load the geofence, fly the
# house patrol route once with the node's route mode, land, stop. Run in WSL:
#
#   BUILD=~/build/shirt_node_routes bash tools/site_patrol.sh [world, default site_home] [plan file, default geofence_site.plan]
#
# Needs sim/gazebo/worlds/<world>.sdf (make_world.py --site) and sources/downloads/boundaries/route_house.json
# (tools/kml_site.py). The world's latitude and longitude are the launch point's, so PX4's GPS home and the fence
# agree. Refuses to start while another simulation is up. Logs go to ~/node_logs/site_<time>/ (outside the repo:
# PX4's own flight logs from this world hold the house's position too). Prints sizes, distances and results only.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
WORLD=${1:-site_home}
PLAN=$REPO/sources/downloads/boundaries/${2:-geofence_site.plan}
ROUTE=$REPO/sources/downloads/boundaries/route_house.json
BUILD=${BUILD:-$HOME/build/shirt_node_routes}
BIN=${PX4_DIR:-$HOME/PX4-Autopilot}/build/px4_sitl_default/bin
OUT=$HOME/node_logs/site_$(date +%Y%m%d_%H%M)
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
mkdir -p "$OUT"

if pgrep -x px4 > /dev/null || gz topic -l 2>/dev/null | grep -q "^/world/.*/clock"; then
  echo "a simulation is already running on partition $GZ_PARTITION; not starting another" >&2
  exit 1
fi
for f in "$REPO/sim/gazebo/worlds/$WORLD.sdf" "$PLAN" "$ROUTE" "$BUILD/shirt_node"; do
  [ -e "$f" ] || { echo "missing $f" >&2; exit 1; }
done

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
echo "world $WORLD: PX4 up with a home position after $(( $(date +%s) - START )) s; $(grep -m1 'Starting Gazebo' "$OUT/sim.log")"
python3 "$REPO/tools/fence_upload.py" "$PLAN" 2>&1 | tail -3   # not -I: pymavlink is in the user site-packages
python3 -I "$REPO/tools/gz_rate.py" "$WORLD" 10
python3 -I "$REPO/tools/score_route.py" record "$WORLD" "$OUT/track.csv" > "$OUT/record.log" 2>&1 &
REC=$!
H=$(python3 -I -c "import json,sys; print(json.load(open(sys.argv[1]))['height_m'])" "$ROUTE")
timeout 600 "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=route route_file="$ROUTE" component=groundstation \
  takeoff_alt_m="$H" hold_alt_m="$H" start_at_home=true log_dir="$OUT/node" > "$OUT/node.log" 2>&1
echo "node exit $?: $(grep -E 'route complete|route engaged' "$OUT/node.log" | sed 's/^ *//' | tr '\n' ';')"
"$BIN/px4-commander" land > /dev/null 2>&1
LANDED=no
for _ in $(seq 1 60); do
  "$BIN/px4-listener" vehicle_status -n 1 2>/dev/null | grep -q "arming_state: 1" && { LANDED=yes; break; }
  sleep 1
done
sleep 1
kill -TERM "$REC" 2>/dev/null; wait "$REC" 2>/dev/null
echo "landed and disarmed: $LANDED"
grep -i "geofence\|fence" "$OUT/sim.log" | grep -v "^$" | sed 's/^/  PX4: /' | head -5
bash "$REPO/sim/gazebo/stop_sim.sh" > /dev/null 2>&1
python3 -I - "$ROUTE" "$OUT/track.csv" "$REPO/sources/downloads/boundaries/site.json" <<'PY'
import json, math, sys
route = json.load(open(sys.argv[1]))
site = json.load(open(sys.argv[3]))
rows = [tuple(float(v) for v in l.split(",")) for l in open(sys.argv[2]).read().splitlines()[1:] if l.strip()]
pts = route["points"] + [route["points"][0]]
def seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
def inside(poly, p):
    x, y, c = p[0], p[1], False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c
house = site["polygons"]["house_area"]
fly = [r for r in rows if r[4] > 0.5]
err = sorted(min(seg((r[2], r[3]), a, b) for a, b in zip(pts, pts[1:])) for r in fly if r[4] > route["height_m"] - 0.5)
edge = min(min(seg((r[2], r[3]), house[i], house[(i + 1) % len(house)]) for i in range(len(house))) for r in fly)
hb = site["house_block"]; c, s = math.cos(math.radians(hb["yaw_deg"])), math.sin(math.radians(hb["yaw_deg"]))
def to_block(r):
    dx, dy = r[2] - hb["x"], r[3] - hb["y"]; u, v = abs(dx * c + dy * s) - hb["length_m"] / 2, abs(-dx * s + dy * c) - hb["width_m"] / 2
    return math.hypot(max(u, 0), max(v, 0))
far = max(math.hypot(r[2], r[3]) for r in fly) if fly else 0
print(f"true track: {len(fly)} airborne samples; all inside the house area: {all(inside(house, (r[2], r[3])) for r in fly)}; "
      f"least distance to its edge {edge:.2f} m; least distance to the placeholder house block {min(map(to_block, fly)):.2f} m; "
      f"track error at patrol height median {err[len(err) // 2]:.2f} m, 95% {err[int(0.95 * (len(err) - 1))]:.2f} m, max {err[-1]:.2f} m; "
      f"farthest from the launch point {far:.1f} m")
PY
echo "logs in $OUT"
