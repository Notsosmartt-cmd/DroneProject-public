#!/bin/bash
# Pi 4 heat soak: all four cores at full load, then a cool-down, logging temperature, ARM clock and throttle flags.
#   bash heat_soak.sh [load_minutes=20] [cool_minutes=5] [out_dir=~/bench/results]
# Throttle flags (vcgencmd get_throttled): bit 0 under-voltage now, 1 clock capped now, 2 throttled now,
# 3 soft temperature limit now; bits 16-19 the same "since boot". 0x0 means none ever.
LOAD_MIN=${1:-20}
COOL_MIN=${2:-5}
OUT=${3:-$HOME/bench/results}
mkdir -p "$OUT"
CSV="$OUT/heat_soak_$(date +%Y%m%d_%H%M).csv"
echo "t_s,phase,temp_c,arm_mhz,throttled,load1" > "$CSV"
sample() {
  t=$(vcgencmd measure_temp | sed "s/temp=//; s/'C//")
  c=$(( $(vcgencmd measure_clock arm | cut -d= -f2) / 1000000 ))
  th=$(vcgencmd get_throttled | cut -d= -f2)
  echo "$(( $(date +%s) - START )),$1,$t,$c,$th,$(cut -d' ' -f1 /proc/loadavg)" >> "$CSV"
}
START=$(date +%s)
for _ in 1 2 3 4 5 6; do sample idle; sleep 5; done
stress-ng --cpu 4 --cpu-method matrixprod --timeout "${LOAD_MIN}m" --quiet &
SPID=$!
while kill -0 $SPID 2>/dev/null; do sample load; sleep 5; done
END_COOL=$(( $(date +%s) + COOL_MIN * 60 ))
while [ "$(date +%s)" -lt "$END_COOL" ]; do sample cool; sleep 5; done
echo "done: $CSV"
