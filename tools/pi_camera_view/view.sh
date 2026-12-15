#!/bin/bash
# Live camera view of the Pi in a browser on this PC.
#   bash tools/pi_camera_view/view.sh [--detect] [--roll 0|ccw|cw|180] [--width W --height H --fps N --quality Q]
# Copies camera_stream.py to the Pi, starts it there (Ctrl+C stops it) and prints the address to open.
# The page has Record and Photo buttons; files are saved on the Pi in /home/drone/camera_captures/ and
# `bash tools/pi_camera_view/fetch_captures.sh` copies them to sources/downloads/camera_captures/ on this PC.
# One process at a time may hold the camera: do not run it while the node or a recording is using it.
HERE="$(cd "$(dirname "$0")" && pwd)"
PI=drone@192.168.50.2
KEY="$HOME/.ssh/drone_pi"
scp -q -i "$KEY" "$HERE/camera_stream.py" "$PI:camera_stream.py" || exit 1
echo "Open http://192.168.50.2:8080/ in a browser on this PC (the camera starts when the page opens)."
exec ssh -i "$KEY" -t "$PI" "python3 camera_stream.py $*"
