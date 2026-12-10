#!/usr/bin/env bash
# Render speed test (docs/RENDER_SPEED_PLAN.md): the same stills of every scene rendered with the version 3.1 options and
# with the speed options, one Blender process at a time, into scratch folders under runs/speed/ (git-ignored, never a pool).
#
#   bash speed_test.sh VARIANT "EXTRA OPTIONS" [STILLS]      (Git Bash, from sim/shirt_render)
#   bash speed_test.sh base ""
#   bash speed_test.sh fast "--grass 0.3 --cull 0.1 --expose-once"
#
# Seeds and start numbers are those of version 3.1 batch a, so the first stills of each scene show the same camera,
# people and sky as that batch (the speed options change only how the grass is handed over and how exposure is metered).
set -u
VARIANT=$1; EXTRA=$2; STILLS=${3:-3}
BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
OUT=runs/speed/$VARIANT
mkdir -p "$OUT/logs"
declare -A SEED=([pine_ridge]=301 [city_day]=302 [desert_highway]=303 [summer_garden]=304 [winter_forest]=305 [grass_trees]=306 [grassland]=307)
for scene in grassland grass_trees winter_forest summer_garden city_day pine_ridge desert_highway; do
  t0=$(date +%s)
  "$BLENDER" -b --disable-autoexec "../environments/$scene/scene.blend" --python env_render.py -- \
    --batch "$OUT" --stills "$STILLS" --start 0 --seed "${SEED[$scene]}" --weather mix --camera --no-target 0.25 $EXTRA \
    >"$OUT/logs/$scene.txt" 2>&1
  status=$?
  echo "$(date +%H:%M:%S) $VARIANT $scene exit=$status wall=$(( $(date +%s) - t0 ))s $(grep -c '^V3 ' "$OUT/logs/$scene.txt") stills"
done
