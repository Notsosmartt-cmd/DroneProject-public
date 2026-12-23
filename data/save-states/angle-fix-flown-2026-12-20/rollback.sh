#!/bin/bash
# Puts the drone's Pi program back as it was in this save state (the Pixhawk and the radio were not changed after it). Run on the Pi:  bash ~/save_states/<name>/rollback.sh
set -e; D=$(cd "$(dirname "$0")" && pwd); echo "rolling back to $(basename $D)"
sudo systemctl stop shirt-node
cp -a ~/node_src/pi-follow.txt ~/node_src/pi-follow.rolled_back_from_$(date +%Y%m%d_%H%M%S).txt
cp -a $D/shirt_node ~/node_src/build/node/shirt_node; cp -a $D/pi-follow.txt $D/start_node.sh ~/node_src/; rm -rf ~/node_src/node; cp -a $D/node ~/node_src/node
cd ~ && sha256sum -c --quiet $D/pi.sha256 && echo "program, settings and models as saved"
sudo systemctl start shirt-node; sleep 2; systemctl is-active shirt-node
