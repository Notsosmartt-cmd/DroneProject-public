#!/usr/bin/env bash
# Training tests T7 and T8 (wiki plan page training-tests), after steps 1 and 2 have named the training settings.
#   bash tools/chain_training_tests_t7t8.sh
# Reads sim/shirt_render/runs/audit/scoreboard/training_tests_settings.json (the settings that held; {} for today's) and
# training_tests_reference.txt (the scoreboard name of version 3.2's stills trained with those settings, e.g. cls_t_e12_192).
# T7: the cloth brighter, a third darker, both (sim/shirt_render/view_steps.py); T8: half through the drone camera's look, and every model
# scored again through the look (tools/audit/score_through_look.py). T9 needs no training: tools/audit/render_gap.py.
# Marks, written in the plan before the first run: T7 the fixed tests no loss and, on the real photos, the brightest third of the cloth and
# the darkest third of the crops not below the others (tools/audit/real_miss_factors.py); T8 through the look no loss on the fixed tests.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx training_tests_t7t8 -- "$(cygpath -w "$BASH")" tools/chain_training_tests_t7t8.sh _turn; fi
S=sim/shirt_render/runs/audit/scoreboard; C="python -I tools/audit/compare_versions.py"
REF=$(cat "$S/training_tests_reference.txt")
python -I tools/audit/make_training_test_recipes.py "$(cat "$S/training_tests_settings.json")"
for r in cls_t_bright cls_t_dark cls_t_both cls_t_cam; do
  [ -f "$S/${r}_192/trained.ok" ] && continue
  mkdir -p "$S/${r}_192"
  python -I tools/run_watched.py --watch "$S/${r}_192" --minutes 8 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --seeds 1,2,3,4,5 --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"
done
python -P tools/audit/soup.py $(for r in cls_t_bright cls_t_dark cls_t_both cls_t_cam; do [ -f "$S/${r}_192/trained.ok" ] && echo ${r}_192; done)
for r in cls_t_bright cls_t_dark cls_t_both cls_t_cam; do $C "$REF" ${r}_192 2>&1 | grep -v "^answers"; $C "${REF%_192}_soup4_192" ${r}_soup4_192 2>&1 | grep -v "^answers"; done
python -I tools/audit/variants_table.py 2>&1 | grep -v "^answers" | grep -E "^model|cls_t_(bright|dark|both|cam)|${REF%_192}" | tee tools/audit/results/2026-12-17/training_tests_t7t8.txt
echo "== T7 on the real photos, by the properties that go with a miss"
for r in "${REF%_192}_soup4" cls_t_bright_soup4 cls_t_dark_soup4 cls_t_both_soup4; do python -I tools/audit/real_miss_factors.py --model "$r" 2>&1 | grep -E "^==|cloth brightness|brightness of the crop"; done | tee -a tools/audit/results/2026-12-17/training_tests_t7t8.txt
echo "== T8 through the drone camera's look"
python -I tools/audit/score_through_look.py "$REF" "${REF%_192}_soup4_192" cls_t_cam_192 cls_t_cam_soup4_192 2>&1 | grep -v "^answers" | tee -a tools/audit/results/2026-12-17/training_tests_t7t8.txt
