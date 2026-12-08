#!/bin/bash
# CPU cost of recording video on the Pi 4: the hardware H.264 encoder (h264_v4l2m2m) against software x264,
# fed raw frames from memory at the camera's rate. No camera needed: the frames come from a recorded video, decoded
# once into /dev/shm beforehand so decoding is not counted.
#
#   bash encode_cost.sh <video> [seconds=30]
#
# Feeding frames from a file copies each one into the encoder; with the camera, frames go from the camera's processor
# to the encoder without that copy, so these numbers are an upper bound for the hardware path.
# Output goes to /dev/null (the card's write speed is a separate question).
set -u
SRC=$1
SECS=${2:-30}
OUT=${OUT:-$HOME/bench/encode_cost}
mkdir -p "$OUT"

measure() {  # name, size, then ffmpeg output options
  local name=$1 size=$2
  shift 2
  ffmpeg -hide_banner -loglevel error -stats -f rawvideo -pix_fmt yuv420p -s "$size" -framerate 30 \
    -stream_loop -1 -re -i "/dev/shm/raw_$size.yuv" -t "$SECS" "$@" -f null - 2> "$OUT/$name.ffmpeg.txt" &
  local pid=$!
  sleep 2
  # per-process CPU (100% = one core) and whole-system CPU, once a second
  pidstat -u -p "$pid" 1 $((SECS - 4)) > "$OUT/$name.pidstat.txt" 2>&1 &
  local ps=$!
  mpstat 1 $((SECS - 4)) > "$OUT/$name.mpstat.txt" 2>&1
  wait "$ps" "$pid"
  local cpu sys fps
  cpu=$(awk '/Average/ && $0 !~ /UID/ {print $(NF-2)}' "$OUT/$name.pidstat.txt")
  sys=$(awk '/Average/ {print 100 - $NF}' "$OUT/$name.mpstat.txt")
  fps=$(tr '\r' '\n' < "$OUT/$name.ffmpeg.txt" | grep -o "fps=[ 0-9.]*" | tail -1 | tr -d ' ')
  echo "$name ($size): encoder process ${cpu}% of one core; whole Pi ${sys}% of 4 cores busy; $fps; temp $(vcgencmd measure_temp | cut -d= -f2); throttled $(vcgencmd get_throttled | cut -d= -f2)"
}

for size in 1280x960 1920x1080; do
  if [ ! -f "/dev/shm/raw_$size.yuv" ]; then
    rm -f /dev/shm/raw_*.yuv  # one size at a time: /dev/shm is half the RAM
    ffmpeg -hide_banner -loglevel error -i "$SRC" -frames:v 300 -vf "scale=${size/x/:}" -pix_fmt yuv420p \
      -f rawvideo "/dev/shm/raw_$size.yuv"
  fi
  measure "hw_h264_$size" "$size" -c:v h264_v4l2m2m -b:v 8M
  measure "x264_ultrafast_$size" "$size" -c:v libx264 -preset ultrafast -b:v 8M -threads 4
done
rm -f /dev/shm/raw_*.yuv
