#!/usr/bin/env bash
# SIM_PLAN phase 8: N tracking runs with the node and the detector on the Pi 4, and Gazebo and PX4 on the PC.
#
#   bash node/tests/pi_loop_test.sh [runs] [tracking seconds] [extra node key=value ...]
#   e.g. bash node/tests/pi_loop_test.sh 10 125 identity=colour
#
# Run it in WSL. Needs, already running:
#   - the simulation with a link to the Pi:       bash sim/gazebo/run_sim.sh --headless --world shirt_turns --pi-host 192.168.50.2
#   - the truth bridge aimed at the Pi (scoring): GZ_PARTITION=px4sim python3 -I tools/truth_bridge.py --world shirt_turns \
#                                                   --no-occlusion --quiet --figures-host 192.168.50.2
# The script starts frame_sender (the simulation's camera frames to the Pi over TCP) and, for each run, the node on the
# Pi over SSH; it fetches the Pi's logs and scores them with tools/score_vision.py. The node is the ground station in
# simulation (component=groundstation) and requests Offboard only once the vision lock sees the target.
#
# WSL has no key for the Pi; this uses Windows' ssh.exe and scp.exe with the key at %USERPROFILE%\.ssh\drone_pi
# (override: PI_KEY_WIN=C:\path\to\key, PI_HOST=address).
set -u
RUNS=${1:-10}
TRACK_S=${2:-125}
shift 2 2>/dev/null || true
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
PI_HOST=${PI_HOST:-192.168.50.2}
PI_KEY_WIN=${PI_KEY_WIN:-$(cmd.exe /c 'echo %USERPROFILE%' 2>/dev/null | tr -d '\r')\\.ssh\\drone_pi}
SSH=(ssh.exe -i "$PI_KEY_WIN" -o BatchMode=yes -o ServerAliveInterval=10 "drone@$PI_HOST")
SCP=(scp.exe -i "$PI_KEY_WIN" -o BatchMode=yes -q)
LOG_DIR=${LOG_DIR:-$HOME/node_logs/pi}
PI_LOGS=/home/drone/node_logs
PI_MODEL=${PI_MODEL:-/home/drone/bench/models/yolo11n_320_ncnn_model}
SENDER=${SENDER:-$HOME/build/shirt_node_p8/frame_sender}
WORLD=${WORLD:-shirt_turns}
mkdir -p "$LOG_DIR"
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
LIST=$LOG_DIR/pi_runs.txt
: > "$LIST"

"$SENDER" "$PI_HOST" world="$WORLD" ${SENDER_ARGS:-} > "$LOG_DIR/frame_sender.txt" 2>&1 &
SENDER_PID=$!
trap 'kill $SENDER_PID 2>/dev/null' EXIT
sleep 2
"${SSH[@]}" "mkdir -p $PI_LOGS; vcgencmd get_throttled; vcgencmd measure_temp" | tr '\r' ' ' | sed 's/^/Pi before: /'

for i in $(seq 1 "$RUNS"); do
  out=$LOG_DIR/pi_node_$i.txt
  "${SSH[@]}" "cd ~/node_src && timeout $((TRACK_S + 90)) ./build/node/shirt_node node/config/sim.conf source=vision \
    frame_source=network truth_bind=0.0.0.0 component=groundstation detector_model=$PI_MODEL run_s=$TRACK_S \
    log_dir=$PI_LOGS $*" > "$out" 2>&1
  csv=$(tr -d '\r' < "$out" | grep -o "$PI_LOGS/run_[0-9_]*\.csv" | head -1)
  echo "run $i: $csv ($(grep -E "state .* -> stopped|run time reached|no vision lock" "$out" | tail -1 | sed 's/^\[ *[0-9.]*\] //'))"
  if [ -n "$csv" ]; then
    "${SCP[@]}" "drone@$PI_HOST:$csv" "drone@$PI_HOST:${csv%.csv}_vision.csv" "$(wslpath -w "$LOG_DIR")" 2>/dev/null
    echo "$LOG_DIR/$(basename "$csv")" >> "$LIST"
  fi
  sleep 2
done
"${SSH[@]}" "vcgencmd get_throttled; vcgencmd measure_temp" | tr '\r' ' ' | sed 's/^/Pi after: /'
tail -3 "$LOG_DIR/frame_sender.txt"
python3 -I "$REPO/tools/score_vision.py" --min-s $((TRACK_S - 5)) $(cat "$LIST")
