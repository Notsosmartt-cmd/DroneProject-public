#!/usr/bin/env bash
# On the Pi: two owed tests of wiki problem H11, one after the other, nothing else running. Numbers only, no picture is kept.
#   bash owed_chain.sh OUT_DIR [seconds of the whole chain, default 300]
# Row 9: the shirt model's time per crop at 128 and 192 px: alone, then inside the node's own pipeline on a clip (128, 192, 128, 192).
# Row 6: the node as the service starts it (bench.conf + pi-follow.txt), camera, detector chip and the Pixhawk over TELEM2, standby.
set -u
OUT=$1; SECS=${2:-300}; mkdir -p "$OUT"
NODE=~/node_src/build/node; CONF=~/node_src/node/config/bench.conf
if pgrep -x shirt_node >/dev/null || pgrep -x vision_replay >/dev/null || pgrep rpicam >/dev/null; then echo "something already runs"; exit 1; fi
M128=~/bench/models/shirt_cls_v3.2_a_128_s1_ncnn_model; M192=~/models/shirt_cls_p_base_192_ncnn_model
health() { echo "$(date +%T) $(vcgencmd measure_temp) $(vcgencmd get_throttled) $(vcgencmd measure_clock arm)"; }
health > "$OUT/health.txt"
for r in 1 2; do for s in 128 192; do
  m=$M128; [ $s = 192 ] && m=$M192
  ~/venvs/yolo/bin/python ~/bench/bench_classifier.py --model $m --imgsz $s --crops ~/bench/cls_size/crops --n 400 --out "$OUT/alone_$r" 2>/dev/null | tail -1 >> "$OUT/alone.txt"
done; done
for r in 1 2; do for s in 128 192; do
  m=$M128; [ $s = 192 ] && m=$M192
  timeout -s INT 45 $NODE/vision_replay $CONF frame_source=video video_path=$HOME/bench/bench_v2416_person_720x1280_30fps.mp4 detector=yolo \
    camera_roll_deg=0 image_width=720 image_height=1280 truth_port=0 classifier_model=$m classifier_size=$s log_dir="$OUT/clip_${s}_$r" > "$OUT/clip_${s}_$r.txt" 2>&1
  health >> "$OUT/health.txt"
done; done
keys=$(sed 's/#.*//' "$OUT/pi-follow.txt" | tr -d ' \r' | grep '=')
sudo cat /proc/tty/driver/ttyAMA | tail -1 > "$OUT/uart.txt"
mkdir -p "$OUT/chain"; date +%s.%N > "$OUT/chain_start.txt"
$NODE/shirt_node $CONF $keys announce=true log_dir="$OUT/chain" > "$OUT/chain.txt" 2>&1 &
P=$!
for _ in $(seq $((SECS / 10))); do sleep 10; kill -0 $P 2>/dev/null || break; echo "$(health) cpu $(ps -o %cpu= -p $P) load $(cut -d' ' -f1 /proc/loadavg)" >> "$OUT/health.txt"; done
kill -INT $P 2>/dev/null; wait $P; echo "exit $?" >> "$OUT/chain.txt"
sudo cat /proc/tty/driver/ttyAMA | tail -1 >> "$OUT/uart.txt"
health >> "$OUT/health.txt"; echo finished
