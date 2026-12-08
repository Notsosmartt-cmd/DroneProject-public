#!/bin/bash
# Does recording slow the detector? The node's vision pipeline (vision_replay, C++, INT8 ACIQ YOLO11n at 320 px,
# colour identity) on the same clip three ways: alone, with the hardware H.264 encoder recording 1080p30 beside it,
# and with software x264 recording 1080p30 beside it. Raw frames for the encoder come from /dev/shm as in
# encode_cost.sh.
#
#   bash detect_while_encoding.sh <video> [frames=600]
set -u
SRC=$1
N=${2:-600}
B=$HOME/node_src/build/node
M=$HOME/bench/pv/p320_mixaciq_int8_ncnn_model
T=${DET_THREADS:-4}  # detector threads
CLIP=/dev/shm/clip.avi
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -frames:v "$N" -c copy "$CLIP"
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -frames:v 300 -vf scale=1920:1080 -pix_fmt yuv420p -f rawvideo /dev/shm/raw_1080.yuv

run() {  # name, then the encoder's options (none = no recording)
  local name=$1
  shift
  local epid=""
  if [ $# -gt 0 ]; then
    ffmpeg -hide_banner -loglevel error -f rawvideo -pix_fmt yuv420p -s 1920x1080 -framerate 30 -stream_loop -1 -re \
      -i /dev/shm/raw_1080.yuv "$@" -f null - 2>/dev/null &
    epid=$!
    sleep 2
  fi
  rm -rf "/tmp/dwe_$name"
  "$B/vision_replay" "$HOME/node_src/node/config/sim.conf" video_path="$CLIP" detector_model="$M" detector_size=320 detector_threads="$T" \
    truth_port=0 identity=colour log_dir="/tmp/dwe_$name" > /dev/null 2>&1
  [ -n "$epid" ] && kill "$epid" 2>/dev/null && wait "$epid" 2>/dev/null
  python3 - "$(ls /tmp/dwe_$name/*_vision.csv)" "$name" <<'EOF'
import csv, sys
r = list(csv.DictReader(open(sys.argv[1])))
d = sorted(float(x["detect_ms"]) for x in r)
span = float(r[-1]["done_s"]) - float(r[0]["rx_s"])
print(f"{sys.argv[2]:28s} {len(r)} frames, {len(r) / span:.2f} fps, detector median {d[len(d) // 2]:.1f} ms, "
      f"p95 {d[int(0.95 * len(d))]:.1f} ms")
EOF
}

run alone
run with_hw_h264_1080p30 -c:v h264_v4l2m2m -b:v 8M
run with_x264_1080p30 -c:v libx264 -preset ultrafast -b:v 8M -threads 4
echo "temp $(vcgencmd measure_temp | cut -d= -f2), throttled $(vcgencmd get_throttled | cut -d= -f2)"
rm -f "$CLIP" /dev/shm/raw_1080.yuv
