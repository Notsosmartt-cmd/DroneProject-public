#!/usr/bin/env bash
# Problem C31: row 3 of the next data version. Both recipes trained side by side as far as the guard lets them, then scored.
#   bash tools/chain_row3.sh [SIZE]
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 ANSWER_THREADS=2
Z=${1:-192}; O=tools/audit/results/2026-12-20; mkdir -p "$O"; P=()
for r in cls_r3_less cls_r3_all; do
  python -I tools/heavy_guard.py run --kind training "${r}_$Z" -- python -I tools/audit/scoreboard.py train "sim/shirt_render/recipes/$r.json" --seeds 6,7,8,9,10 --imgsz "$Z" \
    > "sim/shirt_render/runs/audit/scoreboard/${r}_$Z.train.log" 2>&1 & P+=($!)
done
bad=0; for p in "${P[@]}"; do wait "$p" || bad=1; done
[ $bad = 0 ] || { echo "a training failed"; tail -n 5 sim/shirt_render/runs/audit/scoreboard/cls_r3_*_"$Z".train.log; exit 1; }
N="cls_q_all_keep4_$Z cls_r3_less_$Z cls_r3_all_$Z"
python -I tools/heavy_guard.py run --kind small row3_score -- bash -c "python -I tools/audit/compare_versions.py $N > $O/row3_compare_$Z.txt 2>&1; python -I tools/audit/shared_box_rendered.py $N > $O/row3_rendered_$Z.txt 2>&1; python -I tools/audit/shared_box_gap.py $N > $O/row3_real_$Z.txt 2>&1"
for f in compare rendered real; do echo "=== $f"; cat "$O/row3_${f}_$Z.txt"; done
