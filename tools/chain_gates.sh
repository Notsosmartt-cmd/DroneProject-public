#!/usr/bin/env bash
# Station 1 of the iteration loop (docs/STAGED_PLAN.md, vision track step 13): check the instruments before a round
# flies or scores anything. Run in WSL:
#
#   BUILD=~/build/shirt_node_chain bash tools/chain_gates.sh [out dir]
#
# Checks, each printed as ok / FAIL / NOTE:
#   1. the shared flight profile agrees everywhere (tools/flight_profile.py --check);
#   2. the node's unit tests pass, and the node was built after its newest source file;
#   3. the data pools list without an error (sim/shirt_render/pools.py list);
#   4. no simulation is running and at least 6 GB of memory is free;
#   5. the Gazebo figure test (problem S2, wiki/projects/drone/problems/): not built yet, printed as a reminder that the Gazebo sets judge the
#      lock and the flight, not the classifier.
# With an out dir it also writes stamp.txt there: the profile's camera and rungs, the profile file's checksum, the node
# build's time and the figure models' export times, so every result says which simulator it came from (problem
# S11). Exit 1 if any check fails.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
BUILD=${BUILD:-$HOME/build/shirt_node_chain}
OUT=${1:-}
TMP=$(mktemp -d)
fail=0
check() {   # name, command...
  local name=$1
  shift
  if "$@" > "$TMP/out.txt" 2>&1; then
    echo "ok   $name: $(tail -1 "$TMP/out.txt" | cut -c1-140)"
  else
    echo "FAIL $name: $(tail -2 "$TMP/out.txt" | tr '\n' ' ' | cut -c1-200)"
    fail=1
  fi
}
check "flight profile in step" python3 -I "$REPO/tools/flight_profile.py" --check
if [ -x "$BUILD/node_tests" ]; then
  check "node unit tests ($BUILD)" "$BUILD/node_tests"
  newest=$(find "$REPO/node/src" "$REPO/node/tests" -type f \( -name '*.cpp' -o -name '*.hpp' \) -printf '%T@ %p\n' | sort -n | tail -1)
  if [ "$(stat -c %Y "$BUILD/shirt_node")" -lt "${newest%%.*}" ]; then
    echo "FAIL node build is older than ${newest#* }: rebuild (cmake --build $BUILD)"
    fail=1
  else
    echo "ok   node build is newer than every source file"
  fi
else
  echo "FAIL no node build at $BUILD"
  fail=1
fi
check "data pools list" python3 -I "$REPO/sim/shirt_render/pools.py" list
if pgrep -x px4 > /dev/null; then
  echo "FAIL a PX4 is running: one simulation at a time"
  fail=1
else
  echo "ok   no PX4 running"
fi
avail=$(free -g | awk '/^Mem:/ {print $7}')
if [ "${avail:-0}" -lt 6 ]; then echo "FAIL only $avail GB of memory free"; fail=1; else echo "ok   $avail GB of memory free"; fi
echo "NOTE the Gazebo figure test is not built (problem S2, wiki/projects/drone/problems/): the Gazebo sets judge the lock and the flight, not the classifier"
if [ -n "$OUT" ]; then
  mkdir -p "$OUT"
  {
    echo "simulator stamp, $(date '+%Y-%m-%d %H:%M:%S')"
    echo "profile sha1: $(sha1sum "$REPO/sim/flight_profile.json" | cut -c1-12)"
    python3 -I "$REPO/tools/flight_profile.py" --show
    echo "node build: $BUILD, $(date -d "@$(stat -c %Y "$BUILD/shirt_node" 2>/dev/null || echo 0)" '+%Y-%m-%d %H:%M:%S')"
    for d in "$REPO"/sim/gazebo/models/actor_*; do
      [ -f "$d/figure.json" ] && echo "figure $(basename "$d"): exported $(date -d "@$(stat -c %Y "$d/meshes/walk.dae")" '+%Y-%m-%d %H:%M')"
    done
  } > "$OUT/stamp.txt"
  echo "stamp written to $OUT/stamp.txt"
fi
rm -rf "$TMP"
exit $fail
