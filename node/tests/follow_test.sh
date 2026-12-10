#!/usr/bin/env bash
# Slow follow in simulation (STAGED_PLAN Stage 5; added 2026-12-08): N follow runs in the shirt_follow world, then
# tools/score_follow.py. The follow distance and the flight height are a rung of the shared flight profile
# (sim/flight_profile.json): RUNG=r9 by default, the 9 m behind at 5 m of phase 8A; RUNG=r25 is the working distance,
# 2.5 m behind at 2 m up (the owner's close follow). The limits (turn rate, speeds, braking room, the height from the
# picture) are one of the profile's two blocks: NEAR=1 or LIMITS=near passes the goal's (near_limits, the same values
# the config files hold); without either the 9 m limits are passed (far_limits), so the baseline flies as it did;
# LIMITS=config passes none, so the config file's own apply.
# Forward motion is on. Each run starts with the drone flown back over the take-off point facing the course
# (start_at_home); the node then waits up to 150 s for the whole target to be in view and locked before it engages.
#
#   bash node/tests/follow_test.sh [runs] [tracking seconds] [extra node key=value ...]
#   e.g. bash node/tests/follow_test.sh 5 180 vision_min_period_s=0.13 vision_extra_delay_s=0.2
#        RUNG=r25 NEAR=1 WORLD=shirt_follow_mpfb FIGURE=mpfb bash node/tests/follow_test.sh 3 120
#        RUNG=r25 LIMITS=config WORLD=shirt_follow_mpfb FIGURE=mpfb bash node/tests/follow_test.sh 2 100
#
# Needs: sim/gazebo/run_sim.sh --headless --world shirt_follow, and tools/truth_bridge.py --world shirt_follow.
set -u
RUNS=${1:-5}
TRACK_S=${2:-180}
shift 2 2>/dev/null || true
BUILD=${BUILD:-$HOME/build/shirt_node}
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
LOG_DIR=${LOG_DIR:-$HOME/node_logs}
LIST=$LOG_DIR/follow_runs.txt
RUNG=${RUNG:-r9}
WORLD=${WORLD:-shirt_follow}
profile() { python3 -I "$REPO/tools/flight_profile.py" "$@"; }
# shellcheck disable=SC2207
LIMITS=${LIMITS:-${NEAR:+near}}
RUNG_ARGS=($(profile --node-args follow --rung "$RUNG" --limits "${LIMITS:-far}" ${FIGURE:+--figure "$FIGURE"}))
STANDOFF=$(profile --rung-field "$RUNG" standoff_m)
read -r BAND_LO BAND_HI <<< "$(profile --rung-field "$RUNG" band_m)"
FLOOR=$(profile --rung-field "$RUNG" floor_m)
echo "follow rung $RUNG: ${RUNG_ARGS[*]} (pass: $BAND_LO-$BAND_HI m for 90% of frames, never under $FLOOR m)"
mkdir -p "$LOG_DIR"
: > "$LIST"
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
for i in $(seq 1 "$RUNS"); do
  out=$LOG_DIR/follow_node_$i.txt
  timeout $((TRACK_S + 240)) "$BUILD/shirt_node" "$REPO/node/config/sim.conf" source=vision component=groundstation \
    world="$WORLD" forward_enabled=true "${RUNG_ARGS[@]}" lock_wait_s=150 start_at_home=true \
    run_s="$TRACK_S" log_dir="$LOG_DIR" "$@" > "$out" 2>&1
  csv=$(grep -o "$LOG_DIR/run_[0-9_]*\.csv" "$out" | head -1)
  echo "run $i: $csv ($(grep -E "state .* -> stopped|run time reached|no vision lock" "$out" | tail -1 | sed 's/^\[ *[0-9.]*\] //'))"
  [ -n "$csv" ] && echo "$csv" >> "$LIST"
  sleep 2
done
python3 -I "$REPO/tools/score_follow.py" --min-s $((TRACK_S - 10)) --standoff "$STANDOFF" --band-lo "$BAND_LO" --band-hi "$BAND_HI" \
  --min-dist "$FLOOR" $(cat "$LIST")
