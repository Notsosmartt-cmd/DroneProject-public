#!/usr/bin/env bash
# On the Pi (wiki problem S33): the service's behaviour without installing it. A transient unit with shirt-node.service's settings,
# gone when this ends or the Pi restarts: started, its program killed three times (kill -9, as if it crashed), then stopped.
#   bash service_test.sh DIR          DIR holds start_node.sh and pi-follow.txt
set -u
D=$(cd "$1" && pwd); U=shirt-node-test; NL=/home/drone/node_logs
if pgrep -x shirt_node >/dev/null; then echo "the node already runs"; exit 1; fi
sed "s#pi-follow.txt#$D/pi-follow.txt#" "$D/start_node.sh" > "$D/start_test.sh"; chmod +x "$D/start_test.sh"
trap 'sudo systemctl stop $U 2>/dev/null; sudo systemctl reset-failed $U 2>/dev/null' EXIT
now() { cut -d' ' -f1 /proc/uptime; }
ready() {   # seconds from $1 until a log newer than the mark says ready
  for _ in $(seq 600); do
    L=$(find $NL -maxdepth 1 -name 'service_*.txt' -newer "$D/mark" | sort | tail -1)
    if [ -n "$L" ] && grep -q "announced: ready" "$L"; then echo "$(now) $1" | awk '{printf "%.1f", $1-$2}'; return; fi
    sleep 0.1
  done; echo "NOT READY in 60 s"
}
touch "$D/mark"; T=$(now)
sudo systemd-run --quiet --unit=$U -p User=drone -p WorkingDirectory=/home/drone/node_src -p Restart=always -p RestartSec=2 -p KillSignal=SIGINT -p TimeoutStopSec=8 "$D/start_test.sh"
echo "start to ready: $(ready $T) s"
for k in 1 2 3; do
  sleep 4; touch "$D/mark"; sleep 0.05; T=$(now); pkill -9 -x shirt_node; echo "kill $k to ready again: $(ready $T) s, restarts counted $(systemctl show -p NRestarts --value $U)"
done
sleep 3; T=$(now); sudo systemctl stop $U; echo "stop: $(echo "$(now) $T" | awk '{printf "%.1f", $1-$2}') s, result $(systemctl show -p Result --value $U), still running: $(pgrep -xc shirt_node)"
tail -3 "$(ls -t $NL/service_*.txt | head -1)"; grep -hE "connected to PX4|vision: camera" $(find $NL -maxdepth 1 -name 'service_*.txt' -newer "$D/start_test.sh") | cut -c1-90
systemd-analyze | head -1; vcgencmd get_throttled
