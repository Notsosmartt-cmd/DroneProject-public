#!/usr/bin/env bash
# The batch size test (problem D17; marks on its page): 64 and 128 pictures a step against 256, torso classifier first, then the main one.
#   bash tools/chain_batch_size.sh      run again to resume: a finished training is kept. The card's lane is held for the trainings only.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
R=tools/audit/results/2026-12-18; S=sim/shirt_render/runs/audit/scoreboard
lane() { python -I tools/heavy_guard.py run --lane rtx "batch_$1" -- "$(cygpath -w "$BASH")" tools/chain_batch_size.sh _train "$@"; }
if [ "${1:-}" = _train ]; then shift; for r in "$@"; do d=$S/${r}_128; [ -f "$d/trained.ok" ] && continue; mkdir -p "$d"
  python -I tools/run_watched.py --watch "$d" --minutes 10 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --seeds 1,2,3,4,5 --imgsz 128 > "$S/${r}_128.train.log" 2>&1 \
    && touch "$d/trained.ok" && echo "$(date +%H:%M) $r trained" || { echo "$(date +%H:%M) $r FAILED (see $S/${r}_128.train.log)"; exit 1; }; done; exit 0; fi
lane cls_torso2_b64 cls_torso2_b128 || exit 1
python -I tools/audit/torso_pair.py score $R/batch_torso.txt --of cls_torso2_128,cls_torso2_b64_128,cls_torso2_b128_128 > /dev/null 2>&1 && echo "$(date +%H:%M) torso scored" || echo "torso scoring FAILED"
lane cls_q_all_b64 cls_q_all_b128 || exit 1
for b in 64 128; do echo "######## main classifier, $b pictures a step against 256"; python -I tools/audit/compare_versions.py cls_q_all_128 cls_q_all_b${b}_128 2>&1 | grep -v "^answers"; done > $R/batch_main.txt; echo "$(date +%H:%M) main scored"
