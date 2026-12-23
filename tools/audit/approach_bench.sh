#!/usr/bin/env bash
# bash tools/audit/approach_bench.sh ["key=value key=value" ...]   one run for each quoted set    (Git Bash or Ubuntu) builds and runs approach_bench.cpp
[ -d ${DRONE_REPO:-/mnt/g/DroneProject} ] || { MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 bash ${DRONE_REPO:-/mnt/g/DroneProject}/tools/audit/approach_bench.sh "$@" < /dev/null; exit; }
R=${DRONE_REPO:-/mnt/g/DroneProject}; B=/tmp/approach_bench
g++ -O2 -std=c++17 -I$R/node/src $R/tools/audit/approach_bench.cpp $R/node/src/control/follow.cpp $R/node/src/control/controller.cpp -o $B || exit 1
for a in "${@:-}"; do "$B" $a; done
