#!/usr/bin/env bash
# Started by shirt-node.service. bench.conf with the take-off package's settings (pi-follow.txt), in a log of its own.
set -u
cd /home/drone/node_src
for _ in $(seq 60); do [ -e /dev/serial0 ] && rpicam-hello --list-cameras 2>/dev/null | grep -q imx500 && break; sleep 0.5; done
keys=$(sed 's/#.*//' pi-follow.txt | tr -d ' \r' | grep '=')
mkdir -p /home/drone/node_logs
log=/home/drone/node_logs/service_$(date +%Y%m%d_%H%M%S)_$$.txt
echo "up $(cut -d' ' -f1 /proc/uptime) s: starting with $(echo $keys)" > "$log"
exec ./build/node/shirt_node node/config/bench.conf $keys announce=true >> "$log" 2>&1
