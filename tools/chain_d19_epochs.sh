#!/usr/bin/env bash
# Problem D19: does a run whose last 4 epochs are averaged lock on the real clips as a run kept by validation does?
# The three 128 px runs of cls_q_all_epd that trained to the end, each both ways, with the new torso classifier, through the node's chain.
#   [SEEDS="3 4 5"] bash tools/chain_d19_epochs.sh        (reported beside the rendered tests; picks nothing)
# SEEDS: which runs are replayed in this call (the job gives way to flights and goes on later); all six folders are scored at the end.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export MSYS_NO_PATHCONV=1
S=sim/shirt_render/runs/audit/scoreboard/cls_q_all_epd_128; N=sources/downloads/yolo/ncnn; L=tools/audit/results/2026-12-19/d19_real_chain.log
T="128 classifier_torso_model=${DRONE_REPO:-/mnt/g/DroneProject}/$N/shirt_cls_torso2_128_s3_ncnn_model"
A=()
for s in ${SEEDS-3 4 5}; do
  for w in best mean_last4; do
    [ -d "$S/seed$s/weights/${w}_ncnn_model" ] || python -I tools/audit/one_scale.py --export "$S/seed$s/weights/$w.pt" 128 > /dev/null 2>&1
    [ -d "$S/seed$s/weights/${w}_ncnn_model" ] || { echo "no export of run $s $w"; exit 1; }
    A+=("d19_s${s}_${w}:$S/seed$s/weights/${w}_ncnn_model:$T")
  done
done
[ ${#A[@]} -eq 0 ] || bash tools/audit/real_chain_models.sh shirt_node_first23 "${A[@]}" || exit 1
: > "$L"
for s in 3 4 5; do for w in best mean_last4; do
  n=d19_s${s}_${w}; [ -d "sources/downloads/real_lock/models/$n/x" ] && { echo "== $n"; python -I tools/audit/real_lock_score.py "models/$n/x"; } >> "$L" 2>&1
done; done
python -I tools/audit/real_chain_totals.py "$L"
