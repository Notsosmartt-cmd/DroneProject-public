#!/usr/bin/env bash
# Move PX4 simulation logs older than MIN_AGE_MIN from the WSL disk to B:.
#   move_logs.sh size   print the bytes that would move
#   move_logs.sh move   copy each log, verify its sha256, then delete the original
# Called by wsl_cleanup.ps1. SRC, DST and MIN_AGE_MIN can be overridden for a test.
set -euo pipefail
SRC=${SRC:-$HOME/PX4-Autopilot/build/px4_sitl_default/rootfs/log}
DST=${DST:-/mnt/b/DroneProject-SimLogs/px4_sitl_default-rootfs-log}
MIN_AGE_MIN=${MIN_AGE_MIN:-2880}   # logs from the last 2 days stay where the tools look for them

list() { [ -d "$SRC" ] || return 0; (cd "$SRC" && find . -type f -name '*.ulg' -mmin +"$MIN_AGE_MIN" "$@"); }

case "${1:-}" in
  size)
    list -printf '%s\n' | awk '{s+=$1} END {printf "%.0f\n", s}'
    ;;
  move)
    [ -d "$(dirname "$(dirname "$DST")")" ] && [ -d "$(dirname "$DST")" ] || { echo "Destination drive or folder is missing: $(dirname "$DST")"; exit 2; }
    if pgrep -x px4 >/dev/null; then echo "px4 is running; not moving logs"; exit 4; fi
    mkdir -p "$DST"
    moved=0; bad=0
    while IFS= read -r -d '' f; do
      src="$SRC/$f"; dst="$DST/$f"
      sum=$(sha256sum < "$src" | cut -d' ' -f1)
      if [ ! -e "$dst" ]; then
        mkdir -p "$(dirname "$dst")"
        cp --preserve=timestamps -- "$src" "$dst.part"
        mv -n -- "$dst.part" "$dst"
      fi
      if [ "$(sha256sum < "$dst" | cut -d' ' -f1)" = "$sum" ]; then
        printf '%s  %s\n' "$sum" "$f" >> "$DST.sha256"
        rm -- "$src"
        moved=$((moved + 1))
      else
        echo "NOT moved, the file on B: differs: $f"
        bad=$((bad + 1))
      fi
    done < <(list -print0)
    find "$SRC" -mindepth 1 -type d -empty -mmin +"$MIN_AGE_MIN" -delete 2>/dev/null || true
    echo "moved $moved logs, $bad left in place with a problem"
    [ "$bad" -eq 0 ]
    ;;
  *)
    echo "usage: move_logs.sh size|move"; exit 1
    ;;
esac
