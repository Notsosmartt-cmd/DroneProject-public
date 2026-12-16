#!/usr/bin/env bash
# The node's own detector, tracker, shirt model and lock rule on the real clips of 2026-12-12 (problem L16).
#   bash tools/audit/real_lock.sh OUT_NAME [BUILD] ["key=value ..."]      one turn of the gazebo lane; run again to resume
# The clips show people's faces: videos and logs stay under sources/downloads/ (not in git). Reference only: tune nothing on it.
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
NAME=$1; BUILD=${2:-shirt_node_first5}; EXTRA=${3:-}
if [ "${4:-}" != _turn ]; then exec python -I tools/heavy_guard.py run --lane gazebo "real_lock_$NAME" -- "$(cygpath -w "$BASH")" tools/audit/real_lock.sh "$NAME" "$BUILD" "$EXTRA" _turn; fi
V=sources/downloads/real_lock/videos; O=sources/downloads/real_lock/$NAME; mkdir -p "$V" "$O"
for f in RawRealFootage/IMG_2575.MOV RawRealFootage/IMG_264[2-8].[Mm][Oo][Vv]; do
  c=$(basename "${f%.*}"); [ -f "$V/$c.ok" ] && continue
  # ten pictures a second, about the Pi's rate; round=up as the labelled frames were cut, so picture 10 n is labelled second n.
  # Scaled to 1280 on the long side and padded to the camera's 3:4 shape. IMG_2642 lies on its side from second 4 on.
  turn=""; pad="pad=960:1280:(ow-iw)/2:(oh-ih)/2:gray"
  [ "$c" = IMG_2642 ] && turn="transpose=2,"
  case $c in IMG_2642|IMG_2643) pad="pad=1280:960:(ow-iw)/2:(oh-ih)/2:gray";; esac
  ffmpeg -y -loglevel error -nostdin -threads 4 -i "$f" -vf "fps=10:round=up,${turn}scale=1280:1280:force_original_aspect_ratio=decrease:flags=area,$pad" -an -c:v mjpeg -q:v 2 "$V/$c.avi" && touch "$V/$c.ok"
done
for a in "$V"/*.avi; do c=$(basename "$a" .avi); ls "$O/$c"/*.done > /dev/null 2>&1 && continue; rm -rf "${O:?}/$c"; mkdir -p "$O/$c"
  MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash tools/audit/real_lock_one.sh "$BUILD" "$a" "$O/$c" $EXTRA > "$O/$c/replay.txt" 2>&1 && touch "$O/$c/run.done" || echo "$c FAILED: $(tail -1 "$O/$c/replay.txt")"
done
python -I tools/audit/real_lock_score.py "$NAME"
