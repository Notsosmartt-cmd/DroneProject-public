#!/usr/bin/env bash
# Start the Pi's all-night test and copy its numbers here every 10 minutes until it ends (run from Git Bash on the PC).
#   bash tools/pi_overnight/start.sh [HH:MM, when to stop; default 07:30] ["--no-soak --camera-only"]
# Results: tools/audit/results/pi_overnight/<date>/ (system.csv, camera_numbers.csv, night.log, logs/, summary.md).
# Numbers only: no picture is written on the Pi or copied. Frees the camera first (the live page is closed) and opens the
# live page again at the end. The Pi must be on its wall adapter.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
UNTIL=${1:-07:30}; NIGHT=$(date +%Y-%m-%d_%H%M); DEST=tools/audit/results/pi_overnight/$NIGHT
PI=drone@192.168.50.2; SSH=(ssh -i "$HOME/.ssh/drone_pi" -o BatchMode=yes -o ConnectTimeout=10 "$PI")
mkdir -p "$DEST"
"${SSH[@]}" "pgrep -f 'pi_overnight/[n]ight.py' >/dev/null" && { echo "already running on the Pi"; exit 1; }
"${SSH[@]}" "pkill -f [c]amera_stream.py; pkill rpicam-vid; mkdir -p ~/pi_overnight/$NIGHT; cd ~/pi_overnight; setsid nohup python3 ~/pi_overnight/night.py ~/pi_overnight/$NIGHT --until $UNTIL ${2:-} > $NIGHT/console.txt 2>&1 < /dev/null & exit 0"
echo "started $NIGHT, until $UNTIL"
copy() { "${SSH[@]}" "tar -C ~/pi_overnight/$NIGHT -czf - ." 2>/dev/null | tar -xzf - -C "$DEST" 2>/dev/null && python -I tools/pi_overnight/summary.py "$DEST" > "$DEST/summary.md" 2>/dev/null; }
sleep 60
while "${SSH[@]}" "pgrep -f 'pi_overnight/[n]ight.py' >/dev/null"; r=$?; [ $r = 0 ] || [ $r = 255 ]; do
  copy; sleep 600       # 255: the Pi did not answer; it goes on by itself, try again later
done
copy; echo "ended $(date +%T)"; tail -3 "$DEST/night.log"
"${SSH[@]}" "cd ~ && setsid nohup python3 camera_stream.py --quality 90 > /dev/null 2>&1 < /dev/null & exit 0"
