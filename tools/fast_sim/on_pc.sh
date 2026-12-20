#!/bin/bash
# The fast simulator on the PC, for when nothing flies there (wiki problem S36). Inside WSL, through the guard, for example:
#   MSYS_NO_PATHCONV=1 python -I tools/heavy_guard.py run --kind replay --threads 20 fast -- wsl.exe -d Ubuntu-24.04 -- bash /mnt/g/DroneProject/tools/fast_sim/on_pc.sh build NAME
#   on_pc.sh build NAME [COMMIT]          the node as it is in the working copy, or as of a commit
#   on_pc.sh fly NAME [fly.py options] SET[/CASE] ...
#   on_pc.sh starts NAME SET ...          recorded Gazebo sets as starts and autopilot's errors of their own; STARTS=NAME before "fly" flies with them
# Without GPS (problem F9): FAST_NOGPS=1 STARTS=nogps1, the starts of flights that flew so, and --set ground_flow=false: there are no pictures here.
# LIBRARY=NAME as in on_pi.sh. The libraries and starts are copied once from sim/flights/fast_sim/torso2, where on_pi.sh's results are kept.
# BESIDE=1 (with --kind background): beside flights. 4 threads of its own, in the idle class: only when nothing else wants the time.
# (8 cost four flights some 2% of their picture rate, 14.4 to 14.9 a second for 14.6 to 15.0, none disturbed, 2026-12-19, 10:50 to 10:54.)
set -e
if [ -n "${BESIDE:-}" ] && [ -z "${BESIDE_ON:-}" ]; then export BESIDE_ON=1 JOBS=4; exec chrt -i 0 taskset -c 28-31 nice -n 19 bash "$0" "$@"; fi
repo=$(cd "$(dirname "$0")/../.." && pwd); here=$HOME/fast_sim; pack=$repo/sim/flights/fast_sim/torso2
what=$1; name=$2; shift 2
l=${LIBRARY:+_$LIBRARY}; lib=${LIBRARY:-all}.lib
mkdir -p "$here"
[ "$here/$lib" -nt "$pack/$lib" ] || { cp "$pack/$lib" "$here/"; cp -r "$pack/bin$l" "$here/"; touch "$here/$lib"; }
case $what in
build)
    mkdir -p "$here/v$name"
    if [ -n "${1:-}" ]; then git -C "$repo" archive "$1" node | tar xf - -C "$here/v$name"; else tar cf - -C "$repo" node | tar xf - -C "$here/v$name"; fi
    bash "$repo/tools/fast_sim/build.sh" "$here/v$name/node" "$here/build$name" "${JOBS:-18}" ;;
starts)
    cd "$repo" && nice -n 19 python3 -P tools/fast_sim/extract.py "$here/rows_$name" "${JOBS:-4}" "$@" && rm -rf "$here/bin_$name" && python3 -P tools/fast_sim/rows2bin.py "$here/rows_$name" "$here/bin_$name"
    echo "$(ls "$here/bin_$name"/*.drone | wc -l) starts in $here/bin_$name" ;;
fly) l=${STARTS:+_$STARTS}; l=${l:-${LIBRARY:+_$LIBRARY}}
    python3 -P "$repo/tools/fast_sim/fly.py" "$here/build$name" "$here/$lib" "$here/bin$l" --jobs "${JOBS:-20}" "$@" ;;
*) sed -n 2,9p "$0"; exit 2 ;;
esac
