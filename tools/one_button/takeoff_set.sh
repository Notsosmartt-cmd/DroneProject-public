#!/usr/bin/env bash
# A set of automatic take-offs with faults, in one turn of the gazebo lane, about 2 minutes each (Git Bash on the PC):
#   bash tools/one_button/takeoff_set.sh NAME CASES.json        results: sim/flights/takeoff/NAME/CASE/ (git-ignored)
# A PX4 program can lock up in Ubuntu's kernel, where nothing can end it, and every later start then waits for it (2026-12-15):
# a case that leaves no result restarts Ubuntu and is flown once more.
# A case that already has its flight log is skipped, so the same command resumes.
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
export MSYS_NO_PATHCONV=1
OUT=sim/flights/takeoff/${2:-$1}
if [ "$1" = _turn ]; then
  for c in $(python -I -c "import json,sys; d=json.load(open(sys.argv[1])); print(*d.get('cases', d))" "$3" | tr -d '\r'); do
    [ -f "$OUT/$c/flight.ulg" ] && continue
    for try in 1 2; do
    [ -f "$OUT/$c/result.json" ] && break
    if [ $try = 2 ]; then
      [ "$(wsl -l --running -q | tr -d '\0\r' | grep -vc -e '^Ubuntu-24.04$' -e '^$')" = 0 ] || { echo "$c: no result, and another Linux system is running: stopped, Ubuntu not restarted"; exit 1; }
      echo "$c: no result; Ubuntu restarted, flown again"; wsl --shutdown; sleep 8
    fi
    timeout 480 wsl -d Ubuntu-24.04 timeout -k 10 420 python3 -P /mnt/g/DroneProject/tools/one_button/takeoff_case.py "/mnt/g/DroneProject/$OUT" "/mnt/g/DroneProject/$3" "$c" < /dev/null 2>&1 | grep -E "^$c |Error|error" | tail -2
    done
  done
  exit 0
fi
OUT=sim/flights/takeoff/$1; mkdir -p "$OUT"
python -I tools/heavy_guard.py run --lane gazebo "takeoff_$1" -- "$(cygpath -w "$BASH")" tools/one_button/takeoff_set.sh _turn "$1" "$2"
