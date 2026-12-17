#!/usr/bin/env bash
# The training tests (wiki plan page training-tests), on the stills there are; no render.   bash tools/chain_training_tests.sh step1
# step1: T2 (8, 12, 16 epochs, ten runs each, against ten runs of today's recipe), T3 (keep what the model knew: last layer alone,
#        last layer then all at a tenth of the rate, first 4 or 6 layers held, a third or a tenth of the rate), T4 (ready-made
#        augmentation: RandAugment, AugMix, AutoAugment, erasing 0.4); all on version 3.2's stills (cls_p_base), then averaged and compared.
# Marks, written in the plan before the first run: T2 by the rule of tools/chain_epochs.sh (a tie goes to the shorter); T3 and T4: the
# fixed rendered tests no loss of 3 points, and the left-out version better with the range clear of zero (T5 brings that test). A winner
# is trained again with seeds 6 to 10 before it is taken up. Resumes: a recipe with trained.ok is not trained again.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
step=${1:-step1}
if [ "${2:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane rtx "training_tests_$step" -- "$(cygpath -w "$BASH")" tools/chain_training_tests.sh "$step" _turn; fi
S=sim/shirt_render/runs/audit/scoreboard; C="python -I tools/audit/compare_versions.py"
train() {   # recipe, seeds
  [ -f "$S/${1}_192/trained.ok" ] && { echo "$(date +%H:%M) $1 already trained"; return; }
  mkdir -p "$S/${1}_192"
  python -I tools/run_watched.py --watch "$S/${1}_192" --minutes 6 -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$1.json" --seeds "$2" --imgsz 192 > "$S/$1.train.log" 2>&1 \
    && touch "$S/${1}_192/trained.ok" && echo "$(date +%H:%M) $1 trained" || echo "$(date +%H:%M) $1 FAILED (see $S/$1.train.log)"
}
case $step in
step1)
  TEN=1,2,3,4,5,6,7,8,9,10; FIVE=1,2,3,4,5
  for r in cls_t_ref cls_t_e12 cls_t_e8 cls_t_e16; do train $r $TEN; done
  for r in cls_t_lr10 cls_t_lpft cls_t_lr3 cls_t_head cls_t_fr4 cls_t_fr6 cls_t_ra cls_t_am cls_t_aa cls_t_er4; do train $r $FIVE; done
  ALL="cls_t_ref cls_t_e8 cls_t_e12 cls_t_e16 cls_t_head cls_t_lpft cls_t_fr4 cls_t_fr6 cls_t_lr3 cls_t_lr10 cls_t_ra cls_t_am cls_t_aa cls_t_er4"
  python -P tools/audit/soup.py $(for r in $ALL; do [ -f "$S/${r}_192/trained.ok" ] && echo ${r}_192; done)
  echo "== single runs against today's recipe (ten runs)"
  for r in $ALL; do [ $r = cls_t_ref ] || [ ! -f "$S/${r}_192/trained.ok" ] || $C cls_t_ref_192 ${r}_192 2>&1 | grep -v "^answers"; done
  echo "== averaged against today's recipe averaged"
  for r in $ALL; do [ $r = cls_t_ref ] || [ ! -d "$S/${r}_soup4_192" ] || $C cls_t_ref_soup4_192 ${r}_soup4_192 2>&1 | grep -v "^answers"; done
  echo "== all on one page"
  python -I tools/audit/variants_table.py 2>&1 | grep -v "^answers" | grep -E "^model|cls_t_|cls_p_base_192|cls_p_base_soup4" | tee tools/audit/results/2026-12-17/training_tests_step1.txt
  ;;
step2)
  # the winner of step 1 trained again with seeds 6 to 10 under a name of its own, against luck:   bash tools/chain_training_tests.sh step2 RECIPE
  W=$(cat "$S/training_tests_winner.txt"); python -I - "$W" <<'PY'
import json, sys
from pathlib import Path
r = Path("sim/shirt_render/recipes"); d = json.loads((r / f"{sys.argv[1]}.json").read_text()); d["name"] = sys.argv[1] + "_again"
d["about"] += " Trained again with seeds 6 to 10 (training-tests, step 2)."; (r / f"{d['name']}.json").write_text(json.dumps(d, indent=1))
PY
  train ${W}_again 6,7,8,9,10; python -P tools/audit/soup.py ${W}_again_192
  # averages of four against averages of four: cls_t_ref5 is today's recipe seeds 1-5 (an average of nine scores higher by itself)
  echo "== the new seeds alone"; $C cls_t_ref_192 ${W}_again_192 2>&1 | grep -v "^answers"; $C cls_t_ref5_soup4_192 ${W}_again_soup4_192 2>&1 | grep -v "^answers"
  # all ten runs of the winner together, against the ten of today's recipe (single runs, and averages of nine against averages of nine)
  A="$S/${W}_ten_192"; mkdir -p "$A"
  for i in 1 2 3 4 5; do [ -d "$A/seed$i" ] || cp -r "$S/${W}_192/seed$i" "$A/"; cp "$S/${W}_192/answers_seed$i.npz" "$A/"; done
  for i in 6 7 8 9 10; do [ -d "$A/seed$i" ] || cp -r "$S/${W}_again_192/seed$i" "$A/"; cp "$S/${W}_again_192/answers_seed$i.npz" "$A/"; done
  python -I - "$A" <<'PY'
import json, sys
from pathlib import Path
a = Path(sys.argv[1]); w = a.name[:-len("_ten_192")]; d = json.loads((a.parent / f"{w}_192" / "entry.json").read_text())
d["seeds"] = list(range(1, 11)); d["about"] = f"{w} seeds 1-5 and {w}_again seeds 6-10 copied together (training-tests, step 2)."
(a / "entry.json").write_text(json.dumps(d, indent=1)); (a / "trained.ok").touch()
PY
  python -P tools/audit/soup.py ${W}_ten_192
  echo "== ten runs a side"; $C cls_t_ref_192 ${W}_ten_192 2>&1 | grep -v "^answers"; $C cls_t_ref_soup4_192 ${W}_ten_soup4_192 2>&1 | grep -v "^answers"
  ;;
t5t6)
  # T5 and T6 with the settings that held:   bash tools/chain_training_tests.sh t5t6   (settings from $S/training_tests_settings.json)
  python -I tools/audit/make_training_test_recipes.py "$(cat "$S/training_tests_settings.json")"
  for r in cls_t_valout cls_t_core cls_t_core_lb cls_t_core_back cls_t_core_blue cls_t_core_dark cls_t_core_bright; do train $r 1,2,3,4,5; done
  python -P tools/audit/soup.py $(for r in cls_t_valout cls_t_core cls_t_core_lb cls_t_core_back cls_t_core_blue cls_t_core_dark cls_t_core_bright; do [ -f "$S/${r}_192/trained.ok" ] && echo ${r}_192; done)
  echo "== T5: picked on left-out versions, against the same settings picked as now"; $C "$(cat "$S/training_tests_t5_reference.txt")" cls_t_valout_192 2>&1 | grep -v "^answers"
  echo "== T6 against cls_t_core"; for r in cls_t_core_lb cls_t_core_back cls_t_core_blue; do $C cls_t_core_192 ${r}_192 2>&1 | grep -v "^answers"; $C cls_t_core_soup4_192 ${r}_soup4_192 2>&1 | grep -v "^answers"; done
  echo "== T6: the darker half against the brighter"; $C cls_t_core_dark_192 cls_t_core_bright_192 2>&1 | grep -v "^answers"
  python -I tools/audit/variants_table.py 2>&1 | grep -v "^answers" | grep -E "^model|cls_t_" | tee tools/audit/results/2026-12-17/training_tests_t5t6.txt
  ;;
*) echo "unknown step $step"; exit 1 ;;
esac
