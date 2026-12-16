#!/usr/bin/env bash
# The first batch of a version under the new process (wiki plan page data-version-process): render, label, count, train, compare.
#   bash tools/chain_first.sh render | train        each takes the rtx lane in one turn; run again to resume
cd "$(dirname "${BASH_SOURCE[0]}")/.."
W=$1
if [ "${2:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx "first_$W" -- "$(cygpath -w "$BASH")" tools/chain_first.sh "$W" _turn; fi
V=sim/shirt_render/synthetic_data/v3.6.2_2026-12-16_one_job_a_still/batches; S=sim/shirt_render/runs/audit/scoreboard
if [ "$W" = render ]; then
  for b in first modtest; do
    python -I sim/shirt_render/stills_left.py v3.6.2 $b $b --repair | sed "s/^/$(date +%H:%M) $b repair: /"      # after a stop of the PC
    for try in 1 2 3 4 5 6; do            # the queue gives a run three tries; the same command resumes what is left
      python -I sim/shirt_render/batch_sizes.py v3.6.2 $b $b --run >> "$V/$b/queue.log" 2>&1
      left=$(python -I sim/shirt_render/stills_left.py v3.6.2 $b $b | tail -1 | tr -d '\r')
      echo "$(date +%H:%M) $b try $try: $left stills left"; [ "$left" = 0 ] && break; sleep 20
    done
    python -I sim/shirt_render/prepare_v3.py "$V/$b" sources/downloads/yolo/yolo11n.pt > "$V/$b/prepare.log" 2>&1 && echo "$(date +%H:%M) $b crops made" || echo "$(date +%H:%M) $b PREPARE FAILED"
  done
  python -I tools/audit/mix_check.py --batch v3.6.2 first train; python -I tools/audit/mix_check.py --batch v3.6.2 modtest test
  exit 0
fi
python -I tools/audit/mix_check.py sim/shirt_render/recipes/cls_p_all.json || { echo "the mix check failed: nothing trained"; exit 1; }
for r in cls_p_base cls_p_all cls_p_control cls_p_close cls_p_back cls_p_beside cls_p_cover cls_p_pose cls_p_core cls_p_all_s50 cls_p_all_s25; do
  [ -f "$S/${r}_192/trained.ok" ] && continue
  mkdir -p "$S/${r}_192"; python -I tools/run_watched.py --watch "$S/${r}_192" --minutes 6 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"
done
C="python -I tools/audit/compare_versions.py"
$C cls_p_base_192 cls_p_all_192 cls_p_core_192 cls_p_all_s50_192 cls_p_all_s25_192 2>&1 | grep -v "^answers"
$C cls_v3.2_a_192 cls_p_all_192 2>&1 | grep -v "^answers"
$C cls_v3.3_pilot1_192 cls_p_all_192 2>&1 | grep -v "^answers"
$C cls_p_control_192 cls_p_close_192 cls_p_back_192 cls_p_beside_192 cls_p_cover_192 cls_p_pose_192 2>&1 | grep -v "^answers"
