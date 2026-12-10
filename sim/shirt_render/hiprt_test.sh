#!/usr/bin/env bash
# AMD hardware ray tracing (HIP-RT) against plain HIP in the tree places (docs/RENDER_SPEED_PLAN.md, second graphics card).
#   bash hiprt_test.sh [STILLS]       (Git Bash, from sim/shirt_render; the AMD card must be free)
# Same seeds three ways into runs/speed/hiprt/<name>/: hip (plain), hip2 (plain again: the run-to-run noise floor) and
# rt (HIP-RT). hiprt_report.py compares times, images and label counts.
set -u
N=${1:-5}
BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
declare -A SEED=([woodland]=906 [woodland_test]=913 [pine_ridge]=901 [street_test]=912)
declare -A FILE=([woodland]=grass_trees [woodland_test]=grass_trees [street_test]=grass_trees [pine_ridge]=pine_ridge)
for place in woodland pine_ridge woodland_test street_test; do
  for mode in hip rt hip2; do
    free=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)")
    if [ "${free:-0}" -lt 16 ]; then echo "$place $mode skipped: ${free} GB free"; continue; fi
    out=runs/speed/hiprt/$mode; mkdir -p "$out"
    extra=""; [ "${FILE[$place]}" != "$place" ] && extra="--scene $place"
    rt=0; [ "$mode" = rt ] && rt=1
    SHIRT_RENDER_DEVICE=HIP SHIRT_HIPRT=$rt "$BLENDER" -b --disable-autoexec "../environments/${FILE[$place]}/scene.blend" --python env_render.py -- \
      --batch "$out" --stills "$N" --start 0 --seed "${SEED[$place]}" --v33 --weather mix --no-target 0.25 $extra > "$out/$place.log" 2>&1
    echo "$(date +%H:%M:%S) $place $mode exit=$? $(grep -c '^V3 ' "$out/$place.log") stills"
  done
done
echo "HIPRT TEST DONE"
