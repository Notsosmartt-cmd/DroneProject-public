#!/bin/bash
# Speed of the node's vision pipeline (vision_replay, C++, 4 threads, colour identity) on the Pi for several detector
# models, on the first N frames of one video, every frame processed.
#
#   bash pipeline_speed.sh <video> <frames> <size> <model dir> [<model dir> ...]
set -u
SRC=$1
N=$2
SIZE=$3
shift 3
B=$HOME/node_src/build/node
CLIP=/dev/shm/clip.avi
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -frames:v "$N" -c copy "$CLIP"
for M in "$@"; do
  name=$(basename "$M")
  rm -rf "/tmp/ps_$name"
  "$B/vision_replay" "$HOME/node_src/node/config/sim.conf" video_path="$CLIP" detector_model="$M" detector_size="$SIZE" \
    truth_port=0 identity=colour log_dir="/tmp/ps_$name" > /dev/null 2>&1
  python3 - "$(ls /tmp/ps_$name/*_vision.csv)" "$name" <<'EOF'
import csv, sys
r = list(csv.DictReader(open(sys.argv[1])))
d = sorted(float(x["detect_ms"]) for x in r)
span = float(r[-1]["done_s"]) - float(r[0]["rx_s"])
print(f"{sys.argv[2]:36s} {len(r)} frames, {len(r) / span:.2f} fps, detector median {d[len(d) // 2]:.1f} ms, "
      f"p95 {d[int(0.95 * len(d))]:.1f} ms")
EOF
done
echo "temp $(vcgencmd measure_temp | cut -d= -f2), throttled $(vcgencmd get_throttled | cut -d= -f2)"
rm -f "$CLIP"
