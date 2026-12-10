#!/usr/bin/env bash
# Coordinator's rule (2026-12-08 23:45): the audit session uses PX4/Gazebo for about 90 minutes; start the patched
# SITL only after px4 has been absent for several minutes after that run.
# Check every 60 s for up to 4 hours. Start when: a simulation has been seen since this loop began and nothing has
# run for 10 minutes since; or, if none is ever seen, nothing has run for 45 minutes.
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)   # this folder: sim/gazebo/px4_patches/test
seen_busy=0
quiet_since=$(date +%s)
for i in $(seq 1 240); do
  busy=0
  pgrep -x px4 > /dev/null && busy=1
  pgrep -f '^gz sim (--verbose|-g)' > /dev/null && busy=1
  GZ_PARTITION=px4sim timeout 10 gz topic -l 2>/dev/null | grep -q clock && busy=1
  now=$(date +%s)
  if [ $busy = 1 ]; then
    [ $seen_busy = 0 ] && echo "$(date +%H:%M:%S) simulation seen running"
    seen_busy=1
    quiet_since=$now
  fi
  quiet=$(( now - quiet_since ))
  if { [ $seen_busy = 1 ] && [ $quiet -ge 600 ]; } || [ $quiet -ge 2700 ]; then
    echo "free at $(date) (quiet ${quiet} s, seen_busy=$seen_busy)"
    bash $S/run_test.sh
    exit $?
  fi
  [ $(( i % 10 )) = 0 ] && echo "$(date +%H:%M:%S) waiting: busy=$busy seen_busy=$seen_busy quiet=${quiet}s"
  sleep 60
done
echo "gave up after 4 hours"
exit 4
