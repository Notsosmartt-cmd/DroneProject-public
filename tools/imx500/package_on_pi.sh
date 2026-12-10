#!/bin/bash
# Last step of an AI Camera export: turn the converter's packerOut.zip into network.rpk on the Pi (imx500-package,
# from the imx500-tools package that imx500-all installs). Run from the PC (Git Bash or WSL):
#
#   bash tools/imx500/package_on_pi.sh <export folder (..._imx_model)> <name on the Pi>
#
# Copies the folder's packerOut.zip and labels.txt to ~/models/<name>/ on the Pi and packages it there; the result is
# ~/models/<name>/network.rpk, the file the node's imx500_network key points at.
set -euo pipefail
SRC=$1
NAME=$2
PI=${PI:-drone@192.168.50.2}
KEY=${KEY:-$HOME/.ssh/drone_pi}
[ -f "$SRC/packerOut.zip" ] || { echo "no packerOut.zip in $SRC"; exit 1; }
ssh -i "$KEY" "$PI" "mkdir -p ~/models/$NAME"
scp -q -i "$KEY" "$SRC/packerOut.zip" "$PI:models/$NAME/"
[ -f "$SRC/labels.txt" ] && scp -q -i "$KEY" "$SRC/labels.txt" "$PI:models/$NAME/"
ssh -i "$KEY" "$PI" "cd ~/models/$NAME && rm -rf pack && imx500-package -i packerOut.zip -o pack >/dev/null && cp pack/network.rpk . && ls -la network.rpk"
