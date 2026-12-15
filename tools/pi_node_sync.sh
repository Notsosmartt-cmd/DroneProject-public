#!/usr/bin/env bash
# Bring the Pi's own copy of the node (~/node_src) in step with this repo, build it there and run its unit tests
# (added 2026-12-10: the Pi's copy still had PX4's stock camera, a 9 m follow and a 2.5 m hover while the simulator
# and the config files here had the flight profile's values).
#
#   bash tools/pi_node_sync.sh            copy node/ (CMakeLists, config, src, tests), build, test, then compare
#   python -I tools/flight_profile.py --check-pi     only compare
#
# Run from Git Bash on the PC. The Pi must answer on 192.168.50.2 and nothing of the project may be running on it.
# The Pi's tree as it was is kept beside the new one as ~/node_src/node.before_<date>. Nothing else on the Pi is touched.
set -eu
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
PI=drone@192.168.50.2
SSH=(ssh -i "$HOME/.ssh/drone_pi" -o BatchMode=yes -o ConnectTimeout=8 "$PI")
"${SSH[@]}" true || { echo "the Pi does not answer on $PI: nothing done"; exit 1; }
if "${SSH[@]}" 'pgrep -x shirt_node >/dev/null || pgrep -x vision_replay >/dev/null'; then
  echo "the node is running on the Pi: nothing done"; exit 1
fi
cd "$REPO"
python -I tools/flight_profile.py --check > /dev/null || { echo "the repo's own places disagree: run tools/flight_profile.py --check first"; exit 1; }
STAMP=$(date +%Y%m%d)
"${SSH[@]}" "cd ~/node_src && rm -rf node.before_$STAMP && cp -a node node.before_$STAMP"
tar -cf - node/CMakeLists.txt node/config node/src node/tests | "${SSH[@]}" 'tar -C ~/node_src -xf -'
# Windows checkouts may carry CR line ends; the Pi's shell scripts and config files must not
"${SSH[@]}" "cd ~/node_src && find node -type f \( -name '*.conf' -o -name '*.sh' -o -name '*.cpp' -o -name '*.hpp' -o -name '*.txt' \) -exec sed -i 's/\r\$//' {} +"
echo "building on the Pi (a few minutes) ..."
"${SSH[@]}" "cd ~/node_src/build/node && cmake --build . -j3 > ~/node_src/build_node_$STAMP.log 2>&1; tail -1 ~/node_src/build_node_$STAMP.log"
"${SSH[@]}" 'cd ~/node_src && ./build/node/node_tests 2>&1 | tail -1 && ./build/node/route_tests 2>&1 | tail -1'
python -I tools/flight_profile.py --check-pi
