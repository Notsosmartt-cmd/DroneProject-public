#!/bin/bash
# Does recording slow the detector? The node's vision pipeline (vision_replay, C++, INT8 ACIQ YOLO11n at 320 px,
# colour identity) on the same clip: alone, with the hardware H.264 encoder recording beside it, and with software
# x264 recording beside it. Raw frames for the encoder come from /dev/shm as in encode_cost.sh.
#
#   bash detect_while_encoding.sh <video> [frames=600]
#
# Options (environment):
#   REC_SIZE=1920x1080   recording size
#   REC_RATE=8M          recording bitrate
#   REC_DIR=             empty: the recording is thrown away; a folder: each recording is written there (MPEG-TS)
#                        (on the SD card, so card writes are included), and its size is printed
#   RUNS="alone hw x264" which runs to do
#   DET_THREADS=4        detector threads
set -u
SRC=$1
N=${2:-600}
B=$HOME/node_src/build/node
M=$HOME/bench/pv/p320_mixaciq_int8_ncnn_model
T=${DET_THREADS:-4}
SIZE=${REC_SIZE:-1920x1080}
RATE=${REC_RATE:-8M}
DIR=${REC_DIR:-}
RUNS=${RUNS:-alone hw x264}
CLIP=/dev/shm/clip.avi
RAW=/dev/shm/raw_rec.yuv
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -frames:v "$N" -c copy "$CLIP"
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -frames:v 300 -vf "scale=${SIZE/x/:}" -pix_fmt yuv420p -f rawvideo "$RAW"
[ -n "$DIR" ] && mkdir -p "$DIR"

run() {  # name, then the encoder's options (none = no recording)
  local name=$1
  shift
  local epid="" out=""
  if [ $# -gt 0 ]; then
    if [ -n "$DIR" ]; then
      # MPEG-TS: the hardware encoder's stream carries its headers in-band, and a file cut off by a power loss
      # still plays up to the cut (an MP4 written by this encoder had no usable headers).
      out="$DIR/$name.ts"
      rm -f "$out"
      ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt yuv420p -s "$SIZE" -framerate 30 -stream_loop -1 -re \
        -i "$RAW" "$@" -f mpegts "$out" 2>/dev/null &
    else
      ffmpeg -hide_banner -loglevel error -f rawvideo -pix_fmt yuv420p -s "$SIZE" -framerate 30 -stream_loop -1 -re \
        -i "$RAW" "$@" -f null - 2>/dev/null &
    fi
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
  if [ -n "$out" ]; then
    python3 - "$out" <<'EOF2'
import json, os, subprocess, sys
f = sys.argv[1]
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                                  "format=duration:stream=codec_name,width,height,nb_read_packets", "-of", "json", f],
                                 capture_output=True, text=True).stdout)
dur = float(info["format"]["duration"])
b = os.path.getsize(f)
st = info["streams"][0]
print(f"  recorded {f}: {st['codec_name']} {st['width']}x{st['height']}, {st['nb_read_packets']} frames, {b / 1e6:.1f} MB "
      f"in {dur:.1f} s = {b * 8 / dur / 1e6:.2f} Mbit/s, {b * 3600 / dur / 1e9:.2f} GB an hour")
EOF2
  fi
}

tag=${SIZE}_${RATE}
for r in $RUNS; do
  case $r in
    alone) run alone ;;
    hw) run "hw_h264_$tag" -c:v h264_v4l2m2m -b:v "$RATE" ;;
    x264) run "x264_$tag" -c:v libx264 -preset ultrafast -b:v "$RATE" -threads 4 ;;
  esac
done
echo "temp $(vcgencmd measure_temp | cut -d= -f2), throttled $(vcgencmd get_throttled | cut -d= -f2)"
rm -f "$CLIP" "$RAW"
