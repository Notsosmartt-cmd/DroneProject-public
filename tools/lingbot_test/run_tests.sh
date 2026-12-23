#!/bin/bash
# One LingBot-Map test run in WSL. Run it through tools/heavy_guard.py (README.md).
#   run_tests.sh <v1-long|v1-balanced|v1-long-sdpa|v2> <courthouse|university|loop|bund|apartment> [extra args]
set -euo pipefail
B=~/lingbot
HERE=${DRONE_REPO:-/mnt/g/DroneProject}/tools/lingbot_test
MODEL=${1:?model}
SCENE=${2:?scene}
shift 2
DAY=$(date +%F)
RES=$HERE/results/$DAY
mkdir -p "$RES"
# FlashInfer compiles its kernels on first use; the compiler comes from the pip CUDA packages if there is no toolkit.
[ -f "$B/cuda_env.sh" ] && source "$B/cuda_env.sh"

v2_scene() { # extract a 2.0 example tar once; print the image folder
  local d=$B/data/v2-examples
  if [ ! -d "$d/$1" ]; then tar -xf "$d/$1.tar" -C "$d"; fi
  local f
  f=$(find "$d/$1" -type f \( -iname '*.png' -o -iname '*.jpg' \) -printf '%h\n' | sort | uniq -c | sort -rn | head -1 | awk '{print $2}')
  echo "$f"
}

case $MODEL in
  v1-long|v1-balanced|v1-long-sdpa)
    CK=$B/weights/v1/lingbot-map-long.pt
    [ "$MODEL" = v1-balanced ] && CK=$B/weights/v1/lingbot-map.pt
    EXTRA=()
    [ "$MODEL" = v1-long-sdpa ] && EXTRA=(--use-sdpa)
    IMG=$B/lingbot-map/example/$SCENE
    [ -d "$IMG" ] || IMG=$(v2_scene "$SCENE")
    TAG=$MODEL-$SCENE
    "$B/venv1/bin/python" "$HERE/run_v1.py" --checkpoint "$CK" --images "$IMG" --out "$RES" --tag "$TAG" "${EXTRA[@]}" "$@" \
      2>&1 | tee "$RES/$TAG.log"
    ;;
  v2|v2-bf16)
    IMG=$(v2_scene "$SCENE")
    TAG=$MODEL-$SCENE
    EXTRA=()
    [ "$MODEL" = v2-bf16 ] && EXTRA=(--backbone-bf16)
    "$B/venv2/bin/python" "$HERE/run_v2.py" --checkpoint "$B/weights/v2/model.safetensors" \
      --config "$B/weights/v2/config.json" --images "$IMG" --out "$RES" --tag "$TAG" "${EXTRA[@]}" "$@" 2>&1 | tee "$RES/$TAG.log"
    ;;
  *) echo "unknown model $MODEL"; exit 2 ;;
esac
mv -f "$RES/$TAG.log" "$RES/$TAG/run.log" 2>/dev/null || true
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv,noheader
