#!/usr/bin/env bash
# How should a version be tested? Size-matched swap and learning curves, from stills already rendered (finding 214).
#   bash tools/chain_process.sh        one turn of the rtx lane; run it again to resume
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx process -- "$(cygpath -w "$BASH")" tools/chain_process.sh _turn; fi
S=sim/shirt_render/runs/audit/scoreboard
for r in cls_v3.2_a_s844 cls_v3.2_s422_plus_v3.6 cls_v3.2_a_s211 cls_v3.6_pilot1_s211; do
  [ -f "$S/${r}_192/trained.ok" ] && continue
  python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"
done
C="python -I tools/audit/compare_versions.py"
$C cls_v3.2_a_s844_192 cls_v3.2_s422_plus_v3.6_192 2>&1 | grep -v "^answers"
$C cls_v3.2_a_s422_192 cls_v3.2_s422_plus_v3.6_192 cls_v3.2_a_s844_192 cls_v3.2_a_s211_192 2>&1 | grep -v "^answers"
$C cls_v3.6_pilot1_192 cls_v3.6_pilot1_s211_192 cls_v3.2_s422_plus_v3.6_192 2>&1 | grep -v "^answers"
