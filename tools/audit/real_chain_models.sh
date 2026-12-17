#!/usr/bin/env bash
# Shirt models through the node's whole chain on the real clips of 2026-12-12 (detector, tracker, shirt model, lock), one output
# folder each, then scored against the labels (training tests, step 6; version 3.7 row A3).
#   bash tools/audit/real_chain_models.sh BUILD NAME:MODEL_DIR:SIZE [NAME:MODEL_DIR:SIZE ...]
# MODEL_DIR: an ncnn export under the repo (sources/downloads/yolo/ncnn/... or sources/downloads/yolo/scaled/..., the latter made by
# tools/audit/one_scale.py so the answers are on today's scale). Everything else is node/config/sim.conf as it stands, the same for
# every model, so run today's model in the same call. Outputs: sources/downloads/real_lock/models/NAME/x (not in git: faces).
# The clips are a reference only: nothing is tuned on them.
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
if [ "${!#}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane gazebo real_chain_models -- "$(cygpath -w "$BASH")" tools/audit/real_chain_models.sh "$@" _turn; fi
B=$1; shift
for spec in "$@"; do
  [ "$spec" = _turn ] && continue
  IFS=: read -r name dir size <<< "$spec"
  [ -d "$dir" ] || { echo "$name: no model at $dir"; continue; }
  MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- nice -n 19 bash tools/audit/lock_variants.sh "$B" "sources/downloads/real_lock/models/$name" \
    sources/downloads/real_lock/videos "x:classifier_model=/mnt/g/DroneProject/$dir classifier_size=$size"
  echo "== $name"; python -I tools/audit/real_lock_score.py "models/$name/x"
done
