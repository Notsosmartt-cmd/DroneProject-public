#!/bin/bash
# Installed on the Pi as /usr/local/bin/pi-power-watch, run by pi-power-watch.service.
# Every 2 s reads vcgencmd get_throttled; writes a line to /var/log/pi-power.log whenever the flags change,
# with the temperature and ARM clock. Bits: 0 under-voltage now, 1 clock capped now, 2 throttled now,
# 3 soft temperature limit now; 16-19 the same "since boot".
LOG=/var/log/pi-power.log
last=""
while true; do
  f=$(vcgencmd get_throttled | cut -d= -f2)
  if [ "$f" != "$last" ]; then
    v=$((f))
    now=""
    (( v & 0x1 )) && now="$now under-voltage"
    (( v & 0x2 )) && now="$now clock-capped"
    (( v & 0x4 )) && now="$now throttled"
    (( v & 0x8 )) && now="$now soft-temp-limit"
    echo "$(date '+%F %T') flags=$f now:[${now:- ok}] $(vcgencmd measure_temp) arm=$(( $(vcgencmd measure_clock arm | cut -d= -f2) / 1000000 ))MHz" >> "$LOG"
    last=$f
  fi
  sleep 2
done
