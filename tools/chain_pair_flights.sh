#!/usr/bin/env bash
# Pairs of shirt classifiers in the simulated follow (wiki round R042; marks there). Git Bash on the PC; run again to resume: a flown part is kept.
#   bash tools/chain_pair_flights.sh [AT_ONCE]
# Arms: now (today's pair), torso2 (today's main + the new torso classifier), q3 (version 3.7's run 3 + the new one). One build for all.
#   place_N  the close follow, 2.5 m behind, the camera as mounted, the Pi's detector and speed, 100 s (chain_gazebo_leg.sh place_gps_200_250)
#   print_N  five hovers of 125 s with the look-alike in another print crossing (scene_phase6.sh, as gt5_print in rounds R027 to R030)
#   the straight-line follow: line14's twelve flights with only the classifiers changed (cases/pair_torso2.json, pair_q3.json; line14 is the control)
# Several at once, each in a slot of its own (tools/sim_slot.sh, problem S34): the straight-line sets through takeoff_set.sh, which finds the
# number by itself; place and print as many at a time as the PC has room for (heavy_guard.py), AT_ONCE at most (the second argument, 6). A part the PC disturbed (tools/audit/pair_flights.py check) is
# set aside and flown again, three times at most.
REPO=${DRONE_REPO:-/mnt/g/DroneProject}; BOARD=$REPO/sim/shirt_render/runs/audit/scoreboard
BUILD_NAME=shirt_node_first38      # first37 plus detector_server; the close follow of part 1 flew with first37
PORT=18791                         # this script's own person finder on the NVIDIA card (tools/sim_detector); its socket inside Ubuntu: SERVER
SERVER=/run/user/1000/sim_detector_$PORT.sock
T2=classifier_torso_model=$BOARD/cls_torso2_128/seed3/weights/best_ncnn_model
Q3=classifier_model=$BOARD/cls_q_all_128/seed3/weights/best_ncnn_model
keys() { case $1 in now) ;; torso2) echo "$T2";; q3) echo "$Q3 $T2";; *) exit 2;; esac; }
if [ "${1:-}" = _wsl ]; then      # inside Ubuntu: _wsl KIND ARM N
  kind=$2 arm=$3 n=$4; O=$REPO/sim/flights/pairs/$arm; mkdir -p "$O"; done_=$O/${kind}_$n.done
  [ -f "$done_" ] && exit 0
  export BUILD=$HOME/build/$BUILD_NAME GZ_IP=127.0.0.1
  if [ "$kind" = place ]; then
    PLACE_ARGS=$(keys "$arm") bash $REPO/tools/chain_gazebo_leg.sh "$O/place_$n" place_gps_200_250_"$n" > "$O/place_$n.log" 2>&1
    logs=$(tail -1 "$O/place_$n/manifest.tsv" | awk -F'\t' '$5 == "done" {print $6}')
  else
    export PX4_PARAM_EKF2_GPS_CTRL=7 PX4_PARAM_EKF2_EV_CTRL=0 PX4_PARAM_EKF2_EV_DELAY=0 PX4_PARAM_EKF2_MAG_TYPE=0 PEOPLE=mpfb_print VIDEO_RUN1=0
    # shellcheck disable=SC2046
    timeout 2400 bash $REPO/tools/scene_phase6.sh grass_trees 5 125 detector_server=$SERVER vision_min_period_s=0.06 $(keys "$arm") > "$O/print_$n.log" 2>&1 || { pkill -f "$BUILD/shirt_node"; bash $REPO/sim/gazebo/stop_sim.sh > /dev/null 2>&1; }
    logs=$(sed -n 's/^logs in //p' "$O/print_$n.log" | tail -1)
  fi
  if [ -n "$logs" ] && [ "$logs" != - ] && ls "$logs"/run_*_vision.csv > /dev/null 2>&1; then
    rm -rf "${O:?}/${kind}_${n}_logs"; cp -r "$logs" "$O/${kind}_${n}_logs"          # the slot's home folder is thrown away
    echo "$logs" > "$done_"; echo "$(date +%H:%M) $kind $n $arm flown: $logs"
  else echo "$(date +%H:%M) $kind $n $arm FAILED (see $O/${kind}_$n.log)"; exit 1; fi
  exit 0
fi
cd "$(dirname "${BASH_SOURCE[0]}")/.."; export MSYS_NO_PATHCONV=1
if [ "${1:-}" = _one ]; then      # KIND ARM N
  k=$2 a=$3 n=$4 O=sim/flights/pairs/$3
  if [ "$k" = line ]; then O=sim/flights/takeoff/pair_$a; mkdir -p "$O"
    for try in 1 2 3 4; do
      [ -f "$O/$n/result.json" ] && [ -f "$O/$n/flight.ulg" ] && exit 0
      python -I tools/heavy_guard.py run --kind flight "pair_${a}_$n" -- wsl -d Ubuntu-24.04 -u root -- bash $REPO/tools/sim_slot.sh "pair_${a}_$n" env SIM_DETECTOR=$SERVER \
        timeout -k 10 420 python3 -P $REPO/tools/one_button/takeoff_case.py "$REPO/$O" "$REPO/tools/one_button/cases/pair_$a.json" "$n" < /dev/null 2>&1 | grep -E "^$n |rror|slot" | tail -2 | sed "s/^/$(date +%H:%M) $a /"
      [ -f "$O/$n/result.json" ] || { echo "$(date +%H:%M) $a $n: no result"; rm -rf "${O:?}/$n"; continue; }
      python -I tools/audit/pair_flights.py check "$O/$n" line | sed "s/^/$(date +%H:%M) $a $n: /"; [ "${PIPESTATUS[0]}" = 0 ] && exit 0
      mkdir -p sim/flights/takeoff/disturbed; mv "$O/$n" "sim/flights/takeoff/disturbed/pair_${a}_${n}_$(date +%m%d_%H%M%S)"
    done; echo "$(date +%H:%M) $a $n: given up"; exit 1
  fi
  for try in 1 2 3; do
    [ -f "$O/${k}_$n.done" ] && exit 0
    kind=flight; [ "$k" = place ] && kind=flight_slow
    python -I tools/heavy_guard.py run --kind $kind "${k}_${a}_$n" -- wsl -d Ubuntu-24.04 -u root -- bash $REPO/tools/sim_slot.sh "${k}_${a}_$n" bash $REPO/tools/chain_pair_flights.sh _wsl "$k" "$a" "$n" < /dev/null 2>&1 | grep -v -i "bogus\|waiting ("
    [ -f "$O/${k}_$n.done" ] || continue
    python -I tools/audit/pair_flights.py check "$O/${k}_${n}_logs" "$k" | sed "s/^/$(date +%H:%M) $k $n $a: /"; [ "${PIPESTATUS[0]}" = 0 ] && exit 0
    t=$(date +%m%d_%H%M%S); mkdir -p "$O/disturbed"; mv "$O/${k}_${n}_logs" "$O/disturbed/${k}_${n}_$t"; rm -f "$O/${k}_$n.done"
  done; echo "$(date +%H:%M) $k $n $a: given up"; exit 1
fi
if [ "${1:-}" = _parts ]; then      # AT_ONCE
  # print looks with the 640 px finder: on the card, one service for all of them; place with the Pi fallback's 320 px one: on the processor
  log=sim/flights/pairs/detector.log; : > "$log"; python -u tools/sim_detector/server.py $PORT >> "$log" 2>&1 < /dev/null & server=$!
  trap 'kill $server 2>/dev/null' EXIT
  until grep -q "ready on the graphics card" "$log"; do kill -0 $server 2>/dev/null || { echo "the person finder did not start: $log"; exit 1; }; sleep 1; done
  { for c in 01 02 03 04 05 06 07 08 09 10 11 12; do for a in torso2 q3; do echo "line $a line_$c"; done; done
    for n in 1 2 3; do for k in place print; do for a in now torso2 q3; do echo "$k $a $n"; done; done; done; } \
    | xargs -P "$2" -L1 "$BASH" tools/chain_pair_flights.sh _one; exit 0
fi
bash tools/chain_pair_flights.sh _parts "${1:-6}"; echo "$(date +%H:%M) all done"
