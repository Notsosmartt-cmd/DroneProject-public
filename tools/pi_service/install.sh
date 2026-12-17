#!/usr/bin/env bash
# bash tools/pi_service/install.sh on|off|status        from Git Bash, the Pi on its cable
# on: puts the service on the Pi and makes it start at power-on. off: takes it out. Back up first (tools/pi_backup/pi_backup.sh diff).
set -eu
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
SSH=(ssh -i "$HOME/.ssh/drone_pi" -o BatchMode=yes -o ConnectTimeout=8 drone@192.168.50.2)
case "${1:-}" in
  on) grep -q '^# *released' tools/one_button/package/pi-follow.txt || { echo "pi-follow.txt is not released: not installed"; exit 1; }
      tar -cf - -C tools/pi_service start_node.sh shirt-node.service -C ../one_button/package pi-follow.txt | "${SSH[@]}" 'tar -C ~/node_src -xf - && cd ~/node_src && sed -i "s/\r\$//" start_node.sh shirt-node.service pi-follow.txt && chmod +x start_node.sh && sudo cp shirt-node.service /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable --now shirt-node' ;;
  off) "${SSH[@]}" 'sudo systemctl disable --now shirt-node' ;;
  status) "${SSH[@]}" 'systemctl is-enabled shirt-node; systemctl is-active shirt-node; tail -5 "$(ls -t ~/node_logs/service_*.txt | head -1)"' ;;
  *) sed -n 2,3p "$0"; exit 1 ;;
esac
