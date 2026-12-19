#!/bin/bash
# The fast simulator on the Pi 4, which is idle while the PC flies (wiki problem S36). From the repo, in Git Bash or WSL:
#   bash tools/fast_sim/on_pi.sh build NAME [COMMIT]          the node as it is in the working copy, or as of a commit (about 2 minutes)
#   bash tools/fast_sim/on_pi.sh fly NAME [fly.py options] SET[/CASE] ...      e.g. fly NAME --n 12 low20 walk41 --set KEY=VALUE
#   bash tools/fast_sim/on_pi.sh library SET ...              adds recorded Gazebo sets to the library of errors (15 s a set)
# Not while a timing runs on the Pi, and not while it flies in the loop ("pi" cases): look with `pgrep shirt_node` first, as this does.
set -e
cd "$(dirname "$0")/../.."
pi="ssh -i $HOME/.ssh/drone_pi -o ConnectTimeout=8 drone@192.168.50.2"
what=$1; shift
$pi 'if pgrep -x shirt_node > /dev/null; then echo "the Pi is flying or measuring (shirt_node runs): not now"; exit 1; fi; mkdir -p ~/fast_sim/repo ~/fast_sim/rows'
tar cf - tools/fast_sim node/config tools/one_button/cases tools/one_button/takeoff_case.py tools/one_button/real_params.py sim/flight_profile.json | $pi 'tar xf - --touch -C ~/fast_sim/repo'
case $what in
build)
    name=$1; from=${2:-}
    if [ -n "$from" ]; then git archive "$from" node; else tar cf - node; fi | $pi "mkdir -p ~/fast_sim/v$name && tar xf - --touch -C ~/fast_sim/v$name"
    $pi "cd ~/fast_sim && bash repo/tools/fast_sim/build.sh v$name/node build$name 4" ;;
fly)
    name=$1; shift
    $pi "cd ~/fast_sim && python3 -P repo/tools/fast_sim/fly.py build$name all.lib bin $*" ;;
library)
    for s in "$@"; do
        ls -d sim/flights/takeoff/"$s"/*/ | while read -r d; do if [ -f "$d/flight.ulg" ] && [ -f "$d/result.json" ]; then ls "$d/flight.ulg" "$d/result.json" "$d"/run_*.csv; fi; done | tar cf - -T - | $pi 'tar xf - --touch -C ~/fast_sim/repo'
        $pi "cd ~/fast_sim/repo && PYTHONPATH=~/shoulder_work/py python3 tools/fast_sim/extract.py ~/fast_sim/rows 4 $s"
    done
    $pi 'cd ~/fast_sim && B=repo/tools/fast_sim && python3 -P $B/rows2bin.py rows bin && g++ -O3 -std=c++17 -o library $B/library.cpp && ./library all.lib bin/*.bin' ;;
*) sed -n 2,8p "$0"; exit 2 ;;
esac
