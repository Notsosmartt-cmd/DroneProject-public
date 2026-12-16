#!/usr/bin/env bash
# Why version 3.2 is better (finding 213): six training sets cut from stills already rendered, five runs each, then the comparisons.
#   bash tools/chain_why32.sh        one turn of the rtx lane; run it again to resume
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx why32 -- "$(cygpath -w "$BASH")" tools/chain_why32.sh _turn; fi
S=sim/shirt_render/runs/audit/scoreboard
for r in cls_v3.2_a_under11 cls_v3.6_pilot1_nobacks cls_v3.6_pilot1_onlytall cls_v3.6_pilot1_lookold cls_v3.6_pilot1_looknew cls_v3.2_a_plus_v3.6; do
  [ -f "$S/${r}_192/trained.ok" ] && continue
  python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"
done
C="python -I tools/audit/compare_versions.py"
$C cls_v3.2_a_s422_192 cls_v3.2_a_under11_192 2>&1 | grep -v "^answers"
$C cls_v3.6_pilot1_192 cls_v3.6_pilot1_nobacks_192 2>&1 | grep -v "^answers"
$C cls_v3.6_pilot1_notall_192 cls_v3.6_pilot1_onlytall_192 2>&1 | grep -v "^answers"
$C cls_v3.6_pilot1_lookold_192 cls_v3.6_pilot1_looknew_192 2>&1 | grep -v "^answers"
$C cls_v3.2_a_192 cls_v3.2_a_plus_v3.6_192 2>&1 | grep -v "^answers"
python -P tools/audit/where_lost.py cls_v3.2_a_s422_192 cls_v3.2_a_under11_192 cls_v3.6_pilot1_192 cls_v3.6_pilot1_nobacks_192 cls_v3.2_a_192 cls_v3.2_a_plus_v3.6_192 2>&1 | grep -v "^answers"
