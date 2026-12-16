#!/usr/bin/env bash
# More epochs or more starts? (the owner's question, 2026-12-16; wiki plan page data-version-process)   bash tools/chain_epochs.sh
# RULE, written before the first run: another length replaces 25 epochs / patience 8 only if it finds more on the fixed rendered
# tests with the range clear of zero and does not find less on the real photos with the range clear of zero; a tie goes to the shorter.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [ "${1:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx epochs -- "$(cygpath -w "$BASH")" tools/chain_epochs.sh _turn; fi
S=sim/shirt_render/runs/audit/scoreboard; C="python -I tools/audit/compare_versions.py"
python -P tools/audit/soup.py cls_p_base_192 cls_p_all_192 cls_v3.2_a_192
$C cls_p_base_192 cls_p_base_soup4_192 2>&1 | grep -v "^answers"; $C cls_p_all_192 cls_p_all_soup4_192 2>&1 | grep -v "^answers"; $C cls_v3.2_a_192 cls_v3.2_a_soup4_192 2>&1 | grep -v "^answers"
for r in cls_p_base_e12 cls_p_base_e25np cls_p_base_e50 cls_p_base_e50p15 cls_p_base_e100 cls_p_all_e25np cls_p_all_e50; do
  [ -f "$S/${r}_192/trained.ok" ] && continue
  mkdir -p "$S/${r}_192"; python -I tools/run_watched.py --watch "$S/${r}_192" --minutes 6 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --imgsz 192 > "$S/$r.train.log" 2>&1 \
    && touch "$S/${r}_192/trained.ok" && echo "$(date +%H:%M) $r trained" || echo "$(date +%H:%M) $r FAILED (see $S/$r.train.log)"
done
python -P tools/audit/soup.py cls_p_base_e50_192 cls_p_all_e50_192
$C cls_p_base_192 cls_p_base_e12_192 cls_p_base_e25np_192 cls_p_base_e50_192 cls_p_base_e50p15_192 cls_p_base_e100_192 cls_p_base_e50_soup4_192 2>&1 | grep -v "^answers"
$C cls_p_all_192 cls_p_all_e25np_192 cls_p_all_e50_192 cls_p_all_e50_soup4_192 2>&1 | grep -v "^answers"
