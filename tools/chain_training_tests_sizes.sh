#!/usr/bin/env bash
# C27's test before a render (wiki plan page training-tests): base36 with every crop under 100 px left out of training, five runs,
# averaged, against cls_p_all.   bash tools/chain_training_tests_sizes.sh
# Mark, written before the run: on the real photos the wearer's middle size third (63% found by today's averaged model) up with the
# range clear of zero, and the fixed rendered tests no loss of 3 points.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx --min-free-gb 20 training_tests_sizes -- "$(cygpath -w "$BASH")" tools/chain_training_tests_sizes.sh _turn; fi
S=sim/shirt_render/runs/audit/scoreboard; C="python -I tools/audit/compare_versions.py"; OUT=tools/audit/results/2026-12-17/training_tests_sizes.txt
r=cls_t_all_nosmall
if [ ! -f "$S/${r}_192/trained.ok" ]; then mkdir -p "$S/${r}_192"
  python -I tools/run_watched.py --watch "$S/${r}_192" --minutes 10 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --seeds 1,2,3,4,5 --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || { echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"; exit 1; }
fi
python -P tools/audit/soup.py ${r}_192
{ $C cls_p_all_192 ${r}_192; $C cls_p_all_soup4_192 ${r}_soup4_192; } 2>&1 | grep -v "^answers" | tee $OUT
echo "== on the real photos, by size and the other properties" | tee -a $OUT
for m in cls_p_all_soup4 ${r}_soup4; do python -I tools/audit/real_miss_factors.py --model "$m" 2>&1 | grep -E "^==|size|height"; done | tee -a $OUT
