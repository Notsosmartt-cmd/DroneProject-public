#!/usr/bin/env bash
# Version 3.5 generator smoke test (agreed 2026-12-10): a few stills of every scene and composed place with --v35, one Blender process at a
# time, into runs/speed/<variant>/ (git-ignored, never a pool). Same layout as speed_test.sh, so speed_report.py reads it.
#
#   bash v35_smoke.sh [VARIANT] [STILLS] [SCENES...]        (Git Bash, from sim/shirt_render)
set -u
VARIANT=${1:-v35smoke}; STILLS=${2:-2}; shift 2 2>/dev/null || true
SCENES=${*:-street street_test woodland woodland_test yard yard_test winter_forest grassland grass_trees summer_garden city_day pine_ridge desert_highway}
BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
OUT=runs/speed/$VARIANT
mkdir -p "$OUT/logs"
declare -A SEED=([pine_ridge]=401 [city_day]=402 [desert_highway]=403 [summer_garden]=404 [winter_forest]=405 [grass_trees]=406
                 [grassland]=407 [yard]=408 [yard_test]=409 [woodland]=410 [street]=411 [street_test]=412 [woodland_test]=413)
declare -A FILE=([yard]=grass_trees [yard_test]=grass_trees [woodland]=grass_trees [street]=grass_trees [street_test]=grass_trees [woodland_test]=grass_trees)
for scene in $SCENES; do
  t0=$(date +%s)
  file=${FILE[$scene]:-$scene}
  extra=""; [ "$file" != "$scene" ] && extra="--scene $scene"
  "$BLENDER" -b --disable-autoexec "../environments/$file/scene.blend" --python env_render.py -- \
    --batch "$OUT" --stills "$STILLS" --start 0 --seed "${SEED[$scene]}" --v35 --weather mix --no-target 0.25 --no-persistent $extra \
    >"$OUT/logs/$scene.txt" 2>&1
  status=$?
  echo "$(date +%H:%M:%S) $VARIANT $scene exit=$status wall=$(( $(date +%s) - t0 ))s $(grep -c '^V3 ' "$OUT/logs/$scene.txt") stills $(grep -c 'CELL FAILED' "$OUT/logs/$scene.txt") failed cells"
done
