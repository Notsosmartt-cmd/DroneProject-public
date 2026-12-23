#!/usr/bin/env bash
# Shirt models through the node's whole chain on the real clips of 2026-12-12 (detector, tracker, shirt model, lock), one output
# folder each, then scored against the labels (training tests, step 6; version 3.7 row A3).
#   bash tools/audit/real_chain_models.sh BUILD NAME:MODEL_DIR:SIZE [NAME:MODEL_DIR:SIZE ...]
# MODEL_DIR: an ncnn export under the repo (sources/downloads/yolo/ncnn/... or sources/downloads/yolo/scaled/..., the latter made by
# tools/audit/one_scale.py so the answers are on today's scale). Everything else is node/config/sim.conf as it stands, the same for
# every model, so run today's model in the same call. Outputs: sources/downloads/real_lock/models/NAME/x (not in git: faces).
# The clips are a reference only: nothing is tuned on them.
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
if [ "${!#}" != _turn ]; then exec python -I tools/heavy_guard.py run --kind replay real_chain_models -- "$(cygpath -w "$BASH")" tools/audit/real_chain_models.sh "$@" _turn; fi
B=$1; shift
# Up to JOBS models at a time (2; 3 clips each, 2 detector threads a clip, low priority). The replay goes by the clip's own time, not the
# clock, so running side by side changes the speed and not the answers (checked 2026-12-18: two models run again, the same totals).
one() { IFS=: read -r name dir size <<< "$1"
  [ -d "$dir" ] || { echo "$name: no model at $dir"; return; }
  MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- nice -n 19 bash tools/audit/lock_variants.sh "$B" "sources/downloads/real_lock/models/$name" \
    sources/downloads/real_lock/videos "x:classifier_model=${DRONE_REPO:-/mnt/g/DroneProject}/$dir classifier_size=$size" < /dev/null; }
S=(); for spec in "$@"; do [ "$spec" = _turn ] || S+=("$spec"); done
for spec in "${S[@]}"; do while [ "$(jobs -rp | wc -l)" -ge "${JOBS:-2}" ]; do wait -n; done; one "$spec" & done; wait
for spec in "${S[@]}"; do n=${spec%%:*}; [ -d "sources/downloads/real_lock/models/$n/x" ] && { echo "== $n"; python -I tools/audit/real_lock_score.py "models/$n/x"; }; done
