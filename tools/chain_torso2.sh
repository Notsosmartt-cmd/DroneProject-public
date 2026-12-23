#!/usr/bin/env bash
# The torso classifier trained again on version 3.7's stills, and the pair tested (problem D18; marks: the MANIFEST.md of pool torso2).
#   NCNN_PKGS=FOLDER bash tools/chain_torso2.sh [BUILD]      run again to resume: a finished batch, training or chain run is kept
# First turn (rtx lane): cut, train, pick, export. Then side by side: the scores (rtx lane) and the node's chain on the real clips (gazebo lane).
cd "$(dirname "${BASH_SOURCE[0]}")/.."
B=${1:-shirt_node_first23}; STEP=${2:-}; R=tools/audit/results/2026-12-18; S=sim/shirt_render/runs/audit/scoreboard
P=sim/shirt_render/synthetic_data/torso2_2026-12-18_upper_body/batches
lane() { python -I tools/heavy_guard.py run --lane rtx "$1" -- "$(cygpath -w "$BASH")" tools/chain_torso2.sh "$B" "$2"; }
cut1() { local o=$P/$1_$2; [ -f "$o/batch.json" ] && return 0
  [ -d "$o" ] && rm -rf "$o"                          # a cut that a crash left half done: no batch.json
  python -I sim/shirt_render/torso_cut.py "$1" "$2" --pool torso2_2026-12-18_upper_body > "$R/torso2_cut_$1_$2.log" 2>&1 && [ -f "$o/batch.json" ] \
    && echo "$(date +%H:%M) cut $1 $2: $(tail -1 "$R/torso2_cut_$1_$2.log")" || { echo "$(date +%H:%M) cut $1 $2 FAILED: $(tail -1 "$R/torso2_cut_$1_$2.log")"; return 1; }; }
train() { local d=$S/$1_128; [ -f "$d/trained.ok" ] && return 0; mkdir -p "$d"
  python -I tools/run_watched.py --watch "$d" --minutes 10 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$1.json" --seeds 1,2,3,4,5 --imgsz 128 > "$S/$1_128.train.log" 2>&1 \
    && touch "$d/trained.ok" && echo "$(date +%H:%M) $1 trained" || { echo "$(date +%H:%M) $1 FAILED (see $S/$1_128.train.log)"; return 1; }; }
case $STEP in
_make)
  cut1 v3.6.2 first & a=$!; { cut1 v3.6 val1 && cut1 v3.6.2 modtest; } & b=$!; wait $a && wait $b || exit 1      # two at a time
  cut1 v3.7 first & a=$!; cut1 v3.7 modtest & b=$!; wait $a && wait $b || exit 1
  train cls_torso2 && train cls_torso2_old && python -I tools/audit/torso_pair.py pick cls_torso2_128 $R/torso2_pick.txt || exit 1 ;;
_score) python -I tools/audit/torso_pair.py score $R/torso2_pair.txt ;;
*)
  lane torso2_make _make || exit 1
  n=$(sed -n 's/^PICKED run //p' $R/torso2_pick.txt); w=$S/cls_torso2_128/seed$n/weights
  [ -d $w/best_ncnn_model ] || python -I tools/audit/one_scale.py --export $w/best.pt 128 > $R/torso2_export.log 2>&1 || { echo "export failed"; exit 1; }
  lane torso2_score _score & sc=$!
  T="128 classifier_torso_model=${DRONE_REPO:-/mnt/g/DroneProject}/$w/best_ncnn_model"; A=("now_torso2:sources/downloads/yolo/ncnn/shirt_cls_v3.2_a_128_s1_ncnn_model:$T")
  for s in 1 2 3 4 5; do A+=("v37_s${s}_torso2:$S/cls_q_all_128/seed$s/weights/best_ncnn_model:$T"); done
  bash tools/audit/real_chain_models.sh "$B" "${A[@]}" > $R/torso2_real_chain.log 2>&1; python -I tools/audit/real_chain_totals.py $R/torso2_real_chain.log
  wait $sc ;;
esac
