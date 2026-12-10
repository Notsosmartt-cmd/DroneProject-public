#!/usr/bin/env bash
# Render one standard-size batch to the end: waits for free memory, runs batch_sizes.py's queue command, and resumes
# after any low-memory stop (the queue skips stills already rendered).
#   bash render_batch.sh VERSION SIZE BATCH [--hip 1]      (Git Bash, from sim/shirt_render)
set -u
V=$1; SIZE=$2; BATCH=$3; shift 3
CMD=$(python -I batch_sizes.py "$V" "$SIZE" "$BATCH" "$@" | sed -n 2p)
DIR=$(echo "$CMD" | awk '{print $4}')
mkdir -p "$DIR"
for try in 1 2 3 4 5 6 7 8; do
  ok=0
  while [ $ok -lt 2 ]; do
    free=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)")
    if [ "${free:-0}" -ge 26 ]; then ok=$((ok+1)); else ok=0; fi
    sleep 45
  done
  echo "$(date '+%Y-%m-%d %H:%M') start (try $try): $CMD" >> "$DIR/render_started.txt"
  eval "$CMD" >> "$DIR/queue.log" 2>&1
  if tail -1 "$DIR/queue.log" | grep -q "ALL DONE"; then echo "$(date '+%Y-%m-%d %H:%M') render complete" >> "$DIR/render_started.txt"; break; fi
done
echo "$(date +%H:%M) $V $BATCH: $(tail -1 "$DIR/queue.log")"
