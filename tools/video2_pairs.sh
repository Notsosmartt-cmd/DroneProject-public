#!/usr/bin/env bash
# Video test set 2 with the pairs of shirt classifiers of rounds R042 and R043, through the node's own pipeline, the pairs side by side (truth_port=0: else all
# but the first stop on the port they share).
#   in Git Bash: python tools/video2_clips.py sim/flights/video2_pairs; MSYS_NO_PATHCONV=1 python -I tools/heavy_guard.py run --kind replay video2_pairs -- wsl -d Ubuntu-24.04 bash /mnt/g/DroneProject/tools/video2_pairs.sh OUT_DIR
set -u
R=${DRONE_REPO:-/mnt/g/DroneProject}; OUT=$1; B=$R/sim/shirt_render/runs/audit/scoreboard; N=$R/sources/downloads/yolo/ncnn; cd $R
SET=$R/sim/shirt_render/synthetic_data/videotest_v2_2026-12-10_goal_follow
export REPLAY=${REPLAY:-$HOME/build/shirt_node_first42/vision_replay}
T1=classifier_torso_model=$N/shirt_cls_torso1_128_s1_ncnn_model T2=classifier_torso_model=$N/shirt_cls_torso2_128_s3_ncnn_model
mkdir -p "$OUT"; rm -f "$OUT/locks.txt"
for c in "$SET"/clips/*/; do [ -s "$OUT/videos/$(basename "$c").avi" ] || { echo "no video of $(basename "$c"): first python tools/video2_clips.py OUT_DIR (Windows; Ubuntu's Python has no OpenCV)"; exit 1; }; done
bash tools/score_video_node.sh "$SET" "$OUT" "now:truth_port=0 $T1" & bash tools/score_video_node.sh "$SET" "$OUT" "torso2:truth_port=0 $T2" &
bash tools/score_video_node.sh "$SET" "$OUT" "q3:truth_port=0 classifier_model=$B/cls_q_all_128/seed3/weights/best_ncnn_model $T2" & wait
sort -k2,2 -k1,1 "$OUT/locks.txt"
