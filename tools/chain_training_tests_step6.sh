#!/usr/bin/env bash
# Training tests step 6 (wiki plan page training-tests): what held, on base36 (versions 3.2 and 3.6.2, recipe cls_p_all), five runs,
# averaged, against cls_p_all.   bash tools/chain_training_tests_step6.sh
# Held after T1 to T8: today's training settings; version 3.6's back stills are in cls_p_all already; the cloth brought to the real
# brightness (T7, aimed form); the camera look (T8) tried with it, since it passed its mark on renders and cost on the phone photos.
# Not here: the node's whole chain on the real clips (tools/audit/real_lock.sh, the gazebo lane), run after with the model that holds.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx training_tests_step6 -- "$(cygpath -w "$BASH")" tools/chain_training_tests_step6.sh _turn; fi
S=sim/shirt_render/runs/audit/scoreboard; C="python -I tools/audit/compare_versions.py"; OUT=tools/audit/results/2026-12-17/training_tests_step6.txt
for r in cls_t_all_bright cls_t_all_bright_cam; do
  [ -f "$S/${r}_192/trained.ok" ] && continue
  mkdir -p "$S/${r}_192"
  python -I tools/run_watched.py --watch "$S/${r}_192" --minutes 10 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --seeds 1,2,3,4,5 --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"
done
python -P tools/audit/soup.py $(for r in cls_t_all_bright cls_t_all_bright_cam; do [ -f "$S/${r}_192/trained.ok" ] && echo ${r}_192; done)
for r in cls_t_all_bright cls_t_all_bright_cam; do $C cls_p_all_192 ${r}_192 2>&1 | grep -v "^answers"; $C cls_p_all_soup4_192 ${r}_soup4_192 2>&1 | grep -v "^answers"; done
python -I tools/audit/variants_table.py 2>&1 | grep -v "^answers" | grep -E "^model|cls_p_all|cls_p_base|cls_t_all_" | tee $OUT
echo "== on the real photos, by the properties that go with a miss" | tee -a $OUT
for r in cls_p_all_soup4 cls_t_all_bright_soup4 cls_t_all_bright_cam_soup4; do python -I tools/audit/real_miss_factors.py --model "$r" 2>&1 | grep -E "^==|cloth brightness|brightness of the crop"; done | tee -a $OUT
echo "== through the drone camera's look" | tee -a $OUT
python -I tools/audit/score_through_look.py cls_p_all_soup4_192 cls_t_all_bright_soup4_192 cls_t_all_bright_cam_soup4_192 2>&1 | grep -v "^answers" | tee -a $OUT
