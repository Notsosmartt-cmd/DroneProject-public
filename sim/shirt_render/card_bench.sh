#!/usr/bin/env bash
# Time one fixed workload under several graphics-card configurations (docs/RENDER_SPEED_PLAN.md, second graphics card).
#   bash card_bench.sh [CONFIG ...]      (Git Bash, from sim/shirt_render; nothing else rendering or training)
# Workload: 120 version 3.3 stills in ten places, runs of 10, fixed seeds, into runs/speed/cards/<config>/ (never a pool).
# Configs: n2 (two processes on the RTX card, today's batches), n3, n2a1 (two RTX + one on the AMD card), n3a1, n2a2.
# With an AMD process the places are routed: the AMD card takes places without dense grass first and never the lawn
# places, Grassland, Winter Forest, Pine Ridge or Summer Garden (the pilot render of 2026-12-09 measured the AMD card at
# 26 s a still in Pine Ridge against about 6 s on the RTX card). card_bench_report.py reads the results.
set -u
WORK="pine_ridge:20:901 city_day:20:902 grassland:10:903 grass_trees:10:904 yard:10:905 woodland:10:906 street:10:907 summer_garden:10:908 winter_forest:10:909 desert_highway:10:910"
PREFER="city_day,woodland,street,desert_highway"
SKIP="winter_forest,grassland,grass_trees,yard,yard_test,pine_ridge,summer_garden"
declare -A OPT=([n2]="--workers 2" [n3]="--workers 3" [n2a1]="--workers 2 --hip-workers 1" [n3a1]="--workers 3 --hip-workers 1"
                [n2a2]="--workers 2 --hip-workers 2" [n1a1]="--workers 1 --hip-workers 1" [n4]="--workers 4")
mkdir -p runs/speed/cards
# Refuse to start on a busy PC (found 2026-12-09: a run beside a simulation and model exports left Windows with 5 GB free).
free=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)")
if [ "${free:-0}" -lt 30 ] || [ "$(tasklist 2>/dev/null | grep -i -c blender)" != "0" ]; then
  echo "not starting: ${free} GB free (30 needed) or Blender already running"; exit 1
fi
rm -f runs/speed/cards/STOP
for cfg in ${*:-n2 n2a1 n3 n3a1 n4 n2a2}; do
  out=runs/speed/cards/$cfg
  rm -rf "$out"; mkdir -p "$out"
  route=""; [[ "$cfg" == *a* ]] && route="--hip-prefer $PREFER --hip-skip $SKIP"
  t0=$(date +%s)
  timeout 3000 python -I render_queue.py "$out" $WORK --chunk 10 ${OPT[$cfg]} $route --min-free-gb 8 --gen "--v33 --weather mix --no-target 0.25" > "$out/queue.log" 2>&1
  status=$?
  wall=$(( $(date +%s) - t0 ))
  stills=$(cat "$out"/logs/*.txt 2>/dev/null | grep -c '^V3 ')
  echo "{\"config\": \"$cfg\", \"options\": \"${OPT[$cfg]} $route\", \"wall_s\": $wall, \"stills\": $stills, \"exit\": $status, \"started\": \"$(date -d @$t0 '+%Y-%m-%d %H:%M')\"}" > "$out/result.json"
  echo "$(date +%H:%M:%S) $cfg exit=$status wall=${wall}s stills=$stills"
  # a stopped or failed configuration ends the whole benchmark (it used to carry on with the next one); touch
  # runs/speed/cards/STOP to end it after the configuration that is running
  if [ $status -ne 0 ] || [ "$stills" -lt 120 ] || [ -f runs/speed/cards/STOP ]; then echo "stopping after $cfg"; break; fi
  sleep 20
done
echo "CARD BENCH DONE"
