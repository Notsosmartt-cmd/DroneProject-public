#!/usr/bin/env bash
# Bench only: the drone camera live on the PC, with the detector's boxes. Git Bash:
#   bash tools/pi_bench/live_view.sh [SECONDS] [detect|clear]      (600 s, detect)
# It stops the drone's program, runs the same program with filming always on, and shows the growing video file about a second or two late.
# The Pi itself starts the drone's program again when the time is up or the window is closed, also when the PC goes away.
set -u
S=${1:-600}; W=${2:-detect}; PI=drone@192.168.50.2; SSH=(ssh -i "$HOME/.ssh/drone_pi" -o BatchMode=yes -o ConnectTimeout=8)
"${SSH[@]}" $PI "cat > /tmp/live_view_pi.sh; rm -f /tmp/live_view.log; nohup flock -n /tmp/live_view.lock bash /tmp/live_view_pi.sh run $S > /tmp/live_view.log 2>&1 < /dev/null &" <<'PIEOF'
cd ~/node_src; sudo systemctl stop shirt-node; trap 'sudo systemctl start shirt-node' EXIT
K=$(sed 's/#.*//' pi-follow.txt | tr -d ' \r' | grep '=')
timeout -s INT -k 15 "$2" ./build/node/shirt_node node/config/bench.conf $K flight_video_always=true announce=true
PIEOF
F=$("${SSH[@]}" $PI 'for i in $(seq 120); do grep -q "recording flight" /tmp/live_view.log 2>/dev/null && F=$(ls -td ~/flight_videos/*/ | head -1) && [ -s "$F/'$W'.ts" ] && { echo "$F"; exit; }; sleep 0.25; done; exit 1') || { echo "no picture came; the Pi says:"; "${SSH[@]}" $PI 'tail -5 /tmp/live_view.log'; exit 1; }
echo "live: $F$W.ts for $S s; close the window to stop"
"${SSH[@]}" $PI "timeout $S tail -c +1 -F $F$W.ts 2>/dev/null" | ffplay -hide_banner -loglevel error -fflags nobuffer -flags low_delay -framedrop -window_title "Drone camera ($W)" -x 600 -y 800 -autoexit -i pipe:0
"${SSH[@]}" $PI 'pkill -INT -x shirt_node; for i in $(seq 60); do systemctl is-active -q shirt-node && break; sleep 0.25; done; echo "the drone program: $(systemctl is-active shirt-node)"'
