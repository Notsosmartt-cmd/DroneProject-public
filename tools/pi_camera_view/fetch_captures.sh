#!/bin/bash
# Copies the Pi's camera recordings and photos to this PC and makes upright copies.
#   bash tools/pi_camera_view/fetch_captures.sh [--roll ccw|cw|180|0] [--no-upright]
#
# From:  the Pi, ~/camera_captures/  (saved there by the Record and Photo buttons of the live view)
# To:    sources/downloads/camera_captures/  in this repo (git-ignored: raw captures are large)
# Files already copied are skipped; a recording still being written (.mjpeg) is skipped.
# The originals stay as the camera saw them (sideways on this mount). For each *_rec.avi and *_photo*.jpg an
# *_upright copy is made with this PC's ffmpeg (default: turned 90 degrees anticlockwise, the mount's fix; the video copy
# is re-encoded as MJPEG, the photo copy is re-compressed). Nothing is deleted on the Pi.
ROLL=ccw
UPRIGHT=1
while [ $# -gt 0 ]; do
  case "$1" in
    --roll) ROLL="$2"; shift 2 ;;
    --no-upright) UPRIGHT=0; shift ;;
    *) echo "unknown option $1"; exit 2 ;;
  esac
done
case "$ROLL" in
  ccw) VF="transpose=2" ;;
  cw) VF="transpose=1" ;;
  180) VF="hflip,vflip" ;;
  0) VF="" ;;
  *) echo "--roll must be ccw, cw, 180 or 0"; exit 2 ;;
esac
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="$HERE/../../sources/downloads/camera_captures"
PI=drone@192.168.50.2
KEY="$HOME/.ssh/drone_pi"
mkdir -p "$DEST"
n=0
for f in $(ssh -i "$KEY" -o BatchMode=yes "$PI" 'ls -1 camera_captures 2>/dev/null'); do
  case "$f" in *.mjpeg) continue ;; esac
  if [ ! -f "$DEST/$f" ]; then
    scp -q -p -i "$KEY" "$PI:camera_captures/$f" "$DEST/$f" && { echo "copied $f"; n=$((n+1)); }
  fi
done
echo "$n new file(s) in $(cd "$DEST" && pwd)"
[ "$UPRIGHT" = 1 ] && [ -n "$VF" ] || exit 0
for f in "$DEST"/*_rec.avi "$DEST"/*_photo*.jpg; do
  [ -f "$f" ] || continue
  case "$f" in *_upright.*) continue ;; esac
  out="${f%.*}_upright.${f##*.}"
  [ -f "$out" ] && continue
  case "$f" in
    *.avi) ffmpeg -nostdin -y -loglevel error -i "$f" -vf "$VF" -c:v mjpeg -q:v 3 "$out" ;;
    *.jpg) ffmpeg -nostdin -y -loglevel error -i "$f" -vf "$VF" -q:v 2 "$out" ;;
  esac && echo "upright copy $(basename "$out")"
done
