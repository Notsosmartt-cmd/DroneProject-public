#!/usr/bin/env bash
# Version 3.6's pilot and its recipes with one row taken out, five runs each, then the comparisons (Git Bash, from the root):
#   bash tools/chain_v36_train.sh        one turn of the rtx lane; run it again to resume (trained recipes are skipped)
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx v36_train -- "$(cygpath -w "$BASH")" tools/chain_v36_train.sh _turn; fi
S=sim/shirt_render/runs/audit/scoreboard
for r in cls_v3.6_pilot1 cls_v3.6_pilot1_notall cls_v3.6_pilot1_nobeside cls_v3.6_pilot1_nocover cls_v3.6_pilot1_wearerbacks; do
  [ -f "$S/${r}_192/trained.ok" ] && continue
  python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"
done
N=cls_v3.6_pilot1
for base in cls_v3.3_pilot1_192 cls_v3.5_pilot1_192 cls_v3.2_a_s422_192; do python -I tools/audit/compare_versions.py $base ${N}_192 2>&1 | grep -v "^answers"; done
python -I tools/audit/compare_versions.py cls_v3.2_a_s422_192 cls_v3.5_pilot1_192 cls_v3.3_pilot1_192 2>&1 | grep -v "^answers"
python -I tools/audit/compare_versions.py ${N}_192 ${N}_notall_192 ${N}_nobeside_192 ${N}_nocover_192 ${N}_wearerbacks_192 2>&1 | grep -v "^answers"
