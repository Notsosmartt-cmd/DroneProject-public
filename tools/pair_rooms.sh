#!/usr/bin/env bash
# The flights of wiki round R042, several at once, each in a room of its own (tools/sim_room.sh). Git Bash on the PC; run again to resume.
#   bash tools/pair_rooms.sh check K       K of line14's flights at once, today's classifiers: exit 0 when every one was steady and good
#   bash tools/pair_rooms.sh fly K         every flight still to come, K at a time
# Takes the gazebo lane for the whole call. A line flight the PC disturbed (steady.py) is set aside and flown again, three times at most.
cd "$(dirname "${BASH_SOURCE[0]}")/.."; export MSYS_NO_PATHCONV=1 R=/mnt/g/DroneProject
MODE=$1 K=$2
if [ "${3:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane gazebo "pair_rooms_$MODE$K" -- "$(cygpath -w "$BASH")" tools/pair_rooms.sh "$MODE" "$K" _turn; fi
room() { wsl -d Ubuntu-24.04 -u root bash $R/tools/sim_room.sh "$@" < /dev/null 2>&1 | grep -v -i "bogus"; }
line() {      # SET CASES CASE
  local set=$1 cases=$2 c=$3 out=sim/flights/takeoff/$1 how; mkdir -p "$out"
  for try in 1 2 3; do
    [ -f "$out/$c/flight.ulg" ] && [ -f "$out/$c/result.json" ] && return 0
    room "${set}_$c" timeout -k 10 420 python3 -P $R/tools/one_button/takeoff_case.py "$R/$out" "$R/$cases" "$c" | grep -E "^$c |Error|error|room" | tail -2 | sed "s/^/$(date +%H:%M) $set /"
    how=$(python -I tools/one_button/steady.py check "$out/$c" | tr -d '\r'); echo "$(date +%H:%M) $set $c: $how"
    case $how in *DISTURBED*) [ "$MODE" = check ] && return 1; mkdir -p sim/flights/takeoff/disturbed; mv "$out/$c" "sim/flights/takeoff/disturbed/${set}_${c}_$(date +%m%d_%H%M%S)";; *) [ -f "$out/$c/result.json" ] && return 0;; esac
  done; echo "$(date +%H:%M) $set $c: given up"; return 1; }
part() { [ -f "sim/flights/pairs/$2/$1_$3.done" ] || room "$1_$2_$3" bash $R/tools/chain_pair_flights.sh _wsl "$1" "$2" "$3"; }      # KIND ARM N
export -f room line part; export MODE
if [ "$MODE" = check ]; then
  S=rooms_check$K; rm -rf "sim/flights/takeoff/$S"
  printf 'line_%02d\n' 1 2 4 5 6 7 8 | head -"$K" | xargs -P "$K" -I{} bash -c 'line "$@"' _ "$S" tools/one_button/cases/line14.json {}
  exit $?
fi
{ for n in 1 2 3; do for a in now torso2 q3; do echo "part place $a $n"; done
    [ $n = 1 ] && for c in 01 02 03 04 05 06 07 08 09 10 11 12; do for a in torso2 q3; do echo "line pair_$a tools/one_button/cases/pair_$a.json line_$c"; done; done
    for a in now torso2 q3; do echo "part print $a $n"; done; done; } | xargs -P "$K" -I{} bash -c '{}'
echo "$(date +%H:%M) all flights done"
