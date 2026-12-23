#!/bin/bash
# The fast simulator of the node as it is now (git HEAD, the box shift in it), the simulated lens where the real one is (+1.0). In WSL, through the guard.
set -e
repo=/mnt/g/DroneProject; h=$HOME/fast_sim; me=$h/lens2; rm -rf "$me"; mkdir -p "$me/src"; cp -r $repo/tools/fast_sim "$me/sim"; git -C $repo archive HEAD node | tar xf - -C "$me/src"
git -C $repo log -1 --format=%h; sed -i 's/MOUNT = -11.62/MOUNT = 1.0/' "$me/sim/geometry.hpp"; grep -c 'MOUNT = 1.0' "$me/sim/geometry.hpp"
bash "$me/sim/build.sh" "$me/src/node" "$h/buildlens2" 4 | tail -1; ls -la ~/build/shirt_node_boxshift/shirt_node
