#!/usr/bin/env bash
# Data version 3.7 (wiki plan page data-version-3-7), one part a call, each in one turn of the rtx lane; run again to resume:
#   bash tools/chain_v37.sh smoke     2 stills in every place, not a pool (runs/speed/v37_smoke)
#   bash tools/chain_v37.sh calib     156 stills, test only: what the label rule gives for each job
#   bash tools/chain_v37.sh first     the first batch: 1,748 training and 750 test stills, their crops and the count (mark 4)
cd "$(dirname "${BASH_SOURCE[0]}")/.."
W=$1
if [ "${2:-}" != _turn ]; then
  # a turn starts at 17 GB free and gives the lane back when memory runs short (exit 3), so nothing is held while other work flies
  for turn in $(seq 300); do
    python -I tools/heavy_guard.py run --lane rtx --min-free-gb 17 "v37_$W" -- "$(cygpath -w "$BASH")" tools/chain_v37.sh "$W" _turn; e=$?
    [ $e = 3 ] || exit $e
    echo "$(date +%H:%M) $W: memory ran short in turn $turn; queued again"; sleep 60
  done
  exit 3
fi
SR=sim/shirt_render; V=$SR/synthetic_data/v3.7_2026-12-18_every_side_and_follow/batches
# two Blender processes need about 26 GB free; with less (other programs on this PC), one, or the queue stops itself under 10 GB
workers() { python -I -c "import sys; sys.path.insert(0, 'sim/shirt_render'); from render_queue import room; print(2 if room()[0] >= 26 else 1)" | tr -d '\r'; }
if [ "$W" = smoke ]; then
  J=(); k=0
  for s in pine_ridge grassland city_day grass_trees yard woodland street summer_garden winter_forest desert_highway yard_test street_test woodland_test; do J+=("$s:2:$((37100 + k))"); k=$((k + 1)); done
  mkdir -p $SR/runs/speed/v37_smoke; N=$(workers)
  (cd $SR && python -I render_queue.py runs/speed/v37_smoke "${J[@]}" --chunk 2 --workers $N --min-free-gb 10 --gen "--v37 --weather mix --no-target 0.15 --no-persistent --jobs plain:1,follow:1,close:1,beside:1")
  e=$?; n=$(ls $SR/runs/speed/v37_smoke/frames/*/still_*.png | wc -l); echo "smoke: $n of 26 stills"
  [ $e != 0 ] && exit $e; [ "$n" = 26 ]; exit $?
fi
case $W in calib) B="calib";; first) B="first modtest";; *) echo "smoke, calib or first"; exit 2;; esac
bad=0
for b in $B; do
  mkdir -p "$V/$b"
  python -I $SR/stills_left.py v3.7 $b $b --repair | sed "s/^/$(date +%H:%M) $b repair: /"
  for try in 1 2 3 4 5 6; do
    python -I $SR/batch_sizes.py v3.7 $b $b --workers "$(workers)" --run >> "$V/$b/queue.log" 2>&1; e=$?
    left=$(python -I $SR/stills_left.py v3.7 $b $b | tail -1 | tr -d '\r')
    echo "$(date +%H:%M) $b try $try: $left stills left"; [ "$left" = 0 ] && break; [ $e = 3 ] && exit 3; sleep 20
  done
  [ "$left" = 0 ] || { echo "$b is not complete: no crops made"; bad=1; continue; }
  python -I $SR/prepare_v3.py "$V/$b" sources/downloads/yolo/yolo11n.pt > "$V/$b/prepare.log" 2>&1 && echo "$(date +%H:%M) $b crops made" || { echo "$(date +%H:%M) $b PREPARE FAILED"; bad=1; }
done
[ $bad = 0 ] || exit 1
python -I tools/audit/mix_v37.py $W
