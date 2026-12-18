#!/usr/bin/env bash
# Data version 3.7: train, average, score (marks: the pool's MANIFEST.md). One turn of the rtx lane; run again to resume (a finished run is kept).
#   bash tools/chain_v37_train.sh [OUT]        starts only when the count of mark 4 passes
cd "$(dirname "${BASH_SOURCE[0]}")/.."
OUT=${1:-tools/audit/results/2026-12-18/v37_scores.txt}
if [ "${2:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx --min-free-gb 17 v37_train -- "$(cygpath -w "$BASH")" tools/chain_v37_train.sh "$OUT" _turn; fi
S=sim/shirt_render/runs/audit/scoreboard; C="python -I tools/audit/compare_versions.py"
python -I tools/audit/mix_v37.py first || { echo "mark 4 missed: nothing trained"; exit 1; }
failed=0
train() {      # RECIPE SIZE
  local d=$S/$1_$2; [ -f "$d/trained.ok" ] && return
  mkdir -p "$d"
  python -I tools/run_watched.py --watch "$d" --minutes 10 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$1.json" --seeds 1,2,3,4,5 --imgsz "$2" > "$S/$1_$2.train.log" 2>&1 \
    && touch "$d/trained.ok" && echo "$(date +%H:%M) $1 at $2 trained" || { echo "$(date +%H:%M) $1 at $2 FAILED (see $S/$1_$2.train.log)"; failed=1; }
}
R="all swap follow plain60 close plain50 beside plain40 core all_s50 all_s25"
pair() { echo; echo "######## $3"; $C "$1_192" "$2_192" 2>&1 | grep -v "^answers"; $C "$1_soup4_192" "$2_soup4_192" 2>&1 | grep -v "^answers"; }
train cls_q_all 192; train cls_q_all 128
[ $failed = 0 ] || exit 1
# the version itself first: its verdict does not wait for the ten comparison sets
E=${OUT%.txt}_first.txt; [ -d "$S/cls_q_all_soup4_192" ] || python -P tools/audit/soup.py cls_q_all_192 > /dev/null || exit 1
[ -s "$E" ] || { pair cls_p_all cls_q_all "the version against its base (marks 1, 2, 5)"; pair cls_p_base cls_q_all "the version against version 3.2, same validation set (mark 2)"
  echo; echo "######## at the node's size"; $C cls_v3.2_a_128 cls_q_all_128 2>&1 | grep -v "^answers"; } > "$E.part" 2>&1 && mv "$E.part" "$E"; echo "$(date +%H:%M) first verdict: $E"; grep -E "^########|VERDICT|REAL PHOTOS" "$E"
for r in $R; do train cls_q_$r 192; done
[ $failed = 0 ] || exit 1
for r in $R; do [ -d "$S/cls_q_${r}_soup4_192" ] || python -P tools/audit/soup.py "cls_q_${r}_192" > /dev/null || exit 1; done
{
  pair cls_p_all cls_q_all "the version against its base (marks 1, 2, 5)"
  pair cls_p_base cls_q_all "the version against version 3.2, same validation set (mark 2)"
  echo; echo "######## at the node's size"; $C cls_v3.2_a_128 cls_q_all_128 2>&1 | grep -v "^answers"
  pair cls_p_all cls_q_swap "change 1: 3.6.2's plain stills against as many of 3.7's"
  pair cls_p_all cls_q_core "change 1: all 700 plain stills added"
  pair cls_q_plain60 cls_q_follow "change 2: follow against as many plain stills"
  pair cls_q_plain50 cls_q_close "change 4: close against as many plain stills"
  pair cls_p_all cls_q_close "change 4: 600 close stills against 250"
  pair cls_q_plain40 cls_q_beside "change 5: beside against as many plain stills"
  pair cls_p_all cls_q_beside "change 5: 520 beside stills against 240"
  pair cls_p_all cls_q_all_s25 "growth: a quarter"; pair cls_p_all cls_q_all_s50 "growth: half"
  echo; echo "######## every model on one measure"; python -I tools/audit/variants_table.py 2>&1 | grep -v "^answers" | grep -E "^model|cls_p_all|cls_p_base|cls_v3.2_a_(128|192|soup)|cls_q_"
  echo; echo "######## change 3: real strangers let in, by the colour of their top"
  python -I tools/audit/real_accepts.py cls_p_all_192 cls_q_all_192 cls_p_all_soup4_192 cls_q_all_soup4_192 2>&1 | grep -E "own cut-off|by their top|others let in"
} > "$OUT" 2>&1
echo "$(date +%H:%M) scored: $OUT"; grep -E "^########|VERDICT|REAL PHOTOS" "$OUT"
