#!/usr/bin/env bash
# Move PX4 simulation logs older than MIN_AGE_MIN from the WSL disk to B:.
#   move_logs.sh size   print the bytes that would move
#   move_logs.sh move   copy each log, verify its sha256, then delete the original
# Called by wsl_cleanup.ps1. Both simulator folders are covered: the usual one and the one with GPS noise
# (tools/one_button/takeoff_case.py picks between them). SRC and DST (one folder instead of both) and MIN_AGE_MIN
# can be overridden for a test.
set -euo pipefail
ARCHIVE=/mnt/b/DroneProject-SimLogs
MIN_AGE_MIN=${MIN_AGE_MIN:-2880}   # logs from the last 2 days stay where the tools look for them
if [ -n "${SRC:-}" ]; then
  SRCS=("$SRC"); DSTS=("${DST:?set DST together with SRC}")
else
  SRCS=("$HOME/PX4-Autopilot/build/px4_sitl_default/rootfs/log" "$HOME/PX4-gpsnoise/build/px4_sitl_default/rootfs/log")
  DSTS=("$ARCHIVE/px4_sitl_default-rootfs-log" "$ARCHIVE/px4_gpsnoise-rootfs-log")
fi

list() { local src=$1; shift; [ -d "$src" ] || return 0; (cd "$src" && find . -type f -name '*.ulg' -mmin +"$MIN_AGE_MIN" "$@"); }

move_folder() {   # source, destination; adds to moved and bad
  local from=$1 to=$2 f src dst sum
  [ -d "$from" ] || return 0
  [ -d "$(dirname "$to")" ] || { echo "Destination drive or folder is missing: $(dirname "$to")"; exit 2; }
  mkdir -p "$to"
  while IFS= read -r -d '' f; do
    src="$from/$f"; dst="$to/$f"
    sum=$(sha256sum < "$src" | cut -d' ' -f1)
    if [ ! -e "$dst" ]; then
      mkdir -p "$(dirname "$dst")"
      cp --preserve=timestamps -- "$src" "$dst.part"
      mv -n -- "$dst.part" "$dst"
    fi
    if [ "$(sha256sum < "$dst" | cut -d' ' -f1)" = "$sum" ]; then
      printf '%s  %s\n' "$sum" "$f" >> "$to.sha256"
      rm -- "$src"
      moved=$((moved + 1))
    else
      echo "NOT moved, the file on B: differs: $src"
      bad=$((bad + 1))
    fi
  done < <(list "$from" -print0)
  find "$from" -mindepth 1 -type d -empty -mmin +"$MIN_AGE_MIN" -delete 2>/dev/null || true
}

case "${1:-}" in
  size)
    for i in "${!SRCS[@]}"; do list "${SRCS[$i]}" -printf '%s\n'; done | awk '{s+=$1} END {printf "%.0f\n", s}'
    ;;
  move)
    if pgrep -x px4 >/dev/null; then echo "px4 is running; not moving logs"; exit 4; fi
    moved=0; bad=0
    for i in "${!SRCS[@]}"; do move_folder "${SRCS[$i]}" "${DSTS[$i]}"; done
    echo "moved $moved logs, $bad left in place with a problem"
    [ "$bad" -eq 0 ]
    ;;
  *)
    echo "usage: move_logs.sh size|move"; exit 1
    ;;
esac
