#!/usr/bin/env bash
# Version 3.7, mark 3: the five 128 px runs through the node's whole chain on the real clips, answers as trained, today's model in the same call.
#   NCNN_PKGS=FOLDER bash tools/audit/chain_v37_node.sh BUILD > LOG      (exports first, then the gazebo lane; NCNN_PKGS: see one_scale.py)
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
D=sim/shirt_render/runs/audit/scoreboard/cls_q_all_128; A=(now_v37:sources/downloads/yolo/ncnn/shirt_cls_v3.2_a_128_s1_ncnn_model:128)
for s in 1 2 3 4 5; do
  w=$D/seed$s/weights; [ -d $w/best_ncnn_model ] || python -I tools/audit/one_scale.py --export $w/best.pt 128 > /dev/null 2>&1 || { echo "run $s: export failed"; exit 1; }
  A+=("v37_s$s:$w/best_ncnn_model:128")
done
bash tools/audit/real_chain_models.sh "$1" "${A[@]}"
