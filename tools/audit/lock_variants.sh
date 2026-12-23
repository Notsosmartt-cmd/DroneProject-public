#!/usr/bin/env bash
# Compare rules of the tracker and the lock on recordings, with the detector's and the classifier's answers kept (problem L17).
#   in WSL: nice -n 19 bash tools/audit/lock_variants.sh BUILD OUT VIDEOS_DIR "name:key=value ..." ["name:..." ...]
# VIDEOS_DIR holds <clip>.avi. The first setup fills OUT/answers/<clip>.txt (slow); the others reuse it.
set -u
B=$1; OUT=$2; VID=$3; shift 3
cd ${DRONE_REPO:-/mnt/g/DroneProject}; mkdir -p "$OUT/answers"
for setup in "$@"; do name=${setup%%:*}; extra=${setup#*:}
  one() { v=$1; c=$(basename "$v" .avi); o="$OUT/$name/$c"; [ -f "$o/run.done" ] && return; rm -rf "$o"; mkdir -p "$o"
    wh=$(sed -n "s/^$c //p" "$VID/sizes.txt")      # sizes.txt beside the clips: "<clip> image_width=.. image_height=.."
    "$HOME/build/$B/vision_replay" node/config/sim.conf video_path="$v" log_dir="$o" $wh person_height_m=1.72 truth_port=0 detector_threads=2 \
      vision_answers="$OUT/answers/$c.txt" $extra > "$o/replay.txt" 2>&1 && touch "$o/run.done" || echo "$name $c FAILED: $(tail -1 "$o/replay.txt")"; }
  export -f one; export OUT B VID name extra
  ls "$VID"/*.avi | xargs -P 3 -I{} bash -c 'one "$@"' _ {}
  echo "$(date +%H:%M) $name done"
done
