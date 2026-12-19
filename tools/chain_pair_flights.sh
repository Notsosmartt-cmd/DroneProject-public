#!/usr/bin/env bash
# Pairs of shirt classifiers in the simulated follow (wiki round R042; marks there). Git Bash on the PC; run again to resume: a flown part is kept.
#   bash tools/chain_pair_flights.sh
# Arms: now (today's pair), torso2 (today's main + the new torso classifier), q3 (version 3.7's run 3 + the new one). One build for all.
#   place_N  the close follow, 2.5 m behind, the camera as mounted, the Pi's detector and speed, 100 s (chain_gazebo_leg.sh place_gps_200_250)
#   print_N  five hovers of 125 s with the look-alike in another print crossing (scene_phase6.sh, as gt5_print in rounds R027 to R030)
#   the straight-line follow: line14's twelve flights with only the classifiers changed (cases/pair_torso2.json, pair_q3.json; line14 is the control)
# Every part is its own turn of the gazebo lane, the arms one after another inside it, a minute between turns so that others get the lane.
REPO=/mnt/g/DroneProject; BOARD=$REPO/sim/shirt_render/runs/audit/scoreboard
BUILD_NAME=shirt_node_first37
T2=classifier_torso_model=$BOARD/cls_torso2_128/seed3/weights/best_ncnn_model
Q3=classifier_model=$BOARD/cls_q_all_128/seed3/weights/best_ncnn_model
keys() { case $1 in now) ;; torso2) echo "$T2";; q3) echo "$Q3 $T2";; *) exit 2;; esac; }
if [ "${1:-}" = _wsl ]; then      # inside Ubuntu: _wsl KIND ARM N
  kind=$2 arm=$3 n=$4; O=$REPO/sim/flights/pairs/$arm; mkdir -p "$O"; done_=$O/${kind}_$n.done
  [ -f "$done_" ] && exit 0
  export BUILD=$HOME/build/$BUILD_NAME
  if [ "$kind" = place ]; then
    PLACE_ARGS=$(keys "$arm") bash $REPO/tools/chain_gazebo_leg.sh "$O/place_$n" place_gps_200_250_"$n" > "$O/place_$n.log" 2>&1
    logs=$(tail -1 "$O/place_$n/manifest.tsv" | awk -F'\t' '$5 == "done" {print $6}')
  else
    export PX4_PARAM_EKF2_GPS_CTRL=7 PX4_PARAM_EKF2_EV_CTRL=0 PX4_PARAM_EKF2_EV_DELAY=0 PX4_PARAM_EKF2_MAG_TYPE=0 PEOPLE=mpfb_print VIDEO_RUN1=0
    # shellcheck disable=SC2046
    timeout 2400 bash $REPO/tools/scene_phase6.sh grass_trees 5 125 $(keys "$arm") > "$O/print_$n.log" 2>&1 || { pkill -f "$BUILD/shirt_node"; bash $REPO/sim/gazebo/stop_sim.sh > /dev/null 2>&1; }
    logs=$(sed -n 's/^logs in //p' "$O/print_$n.log" | tail -1)
  fi
  if [ -n "$logs" ] && [ "$logs" != - ] && ls "$logs"/run_*_vision.csv > /dev/null 2>&1; then echo "$logs" > "$done_"; echo "$(date +%H:%M) $kind $n $arm flown: $logs"
  else echo "$(date +%H:%M) $kind $n $arm FAILED (see $O/${kind}_$n.log)"; exit 1; fi
  exit 0
fi
cd "$(dirname "${BASH_SOURCE[0]}")/.."; export MSYS_NO_PATHCONV=1
if [ "${1:-}" = _turn ]; then      # KIND N, in the lane
  for arm in now torso2 q3; do
    [ -f "sim/flights/pairs/$arm/$2_$3.done" ] && continue
    python -I tools/one_button/steady.py wait 60 > /dev/null || { echo "the PC was not quiet for an hour: stopped"; exit 1; }
    wsl -d Ubuntu-24.04 bash $REPO/tools/chain_pair_flights.sh _wsl "$2" "$arm" "$3" < /dev/null 2>&1 | grep -v bogus
  done; exit 0
fi
part() { [ "$(ls sim/flights/pairs/{now,torso2,q3}/$1_$2.done 2>/dev/null | wc -l)" = 3 ] || { python -I tools/heavy_guard.py run --lane gazebo "pair_$1_$2" -- "$(cygpath -w "$BASH")" tools/chain_pair_flights.sh _turn "$1" "$2"; sleep 60; }; }
line() { bash tools/one_button/takeoff_set.sh "pair_$1" "tools/one_button/cases/pair_$1.json"; sleep 60; }
part place 1; line torso2; part print 1; line q3; part place 2; part print 2; part place 3; part print 3
echo "$(date +%H:%M) all parts done"
