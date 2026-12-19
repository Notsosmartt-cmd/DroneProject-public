#!/bin/bash
# The fast simulator on the PC, for when nothing flies there (wiki problem S36). Inside WSL, through the guard, for example:
#   MSYS_NO_PATHCONV=1 python -I tools/heavy_guard.py run --kind replay --threads 20 fast -- wsl.exe -d Ubuntu-24.04 -- bash /mnt/g/DroneProject/tools/fast_sim/on_pc.sh build NAME
#   on_pc.sh build NAME [COMMIT]          the node as it is in the working copy, or as of a commit
#   on_pc.sh fly NAME [fly.py options] SET[/CASE] ...
# LIBRARY=NAME as in on_pi.sh. The libraries and starts are copied once from sim/flights/fast_sim/torso2, where on_pi.sh's results are kept.
set -e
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
fly) python3 -P "$repo/tools/fast_sim/fly.py" "$here/build$name" "$here/$lib" "$here/bin$l" --jobs "${JOBS:-20}" "$@" ;;
*) sed -n 2,8p "$0"; exit 2 ;;
esac
