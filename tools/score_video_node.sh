#!/usr/bin/env bash
# Score a video test set with the node's own vision pipeline (problem D10, 2026-12-11): each clip's frames become a video,
# vision_replay runs it with node/config/sim.conf plus the setup's overrides, and tools/audit/video_lock_check.py says who
# the lock was on, frame by frame. Run in WSL through the guard:
#   python -I tools/heavy_guard.py run --lane gazebo NAME -- wsl -d Ubuntu-24.04 bash tools/score_video_node.sh SET_DIR OUT_DIR "name:key=value ..." ...
set -u
SET=$1; OUT=$2; shift 2
cd ${DRONE_REPO:-/mnt/g/DroneProject}
for clipdir in "$SET"/clips/*/; do c=$(basename "$clipdir"); v="$OUT/videos/$c.avi"; mkdir -p "$OUT/videos"
  [ -f "$v" ] || python3 -c "
import cv2,glob,sys
fs=sorted(glob.glob(sys.argv[1]+'/frames/frame_*.png')); im=cv2.imread(fs[0]); h,w=im.shape[:2]
vw=cv2.VideoWriter(sys.argv[2],cv2.VideoWriter_fourcc(*'MJPG'),15,(w,h))
[vw.write(cv2.imread(f)) for f in fs]; vw.release()" "$clipdir" "$v"
  for setup in "$@"; do name=${setup%%:*}; extra=${setup#*:}
    ${REPLAY:-$HOME/build/shirt_node_chain/vision_replay} node/config/sim.conf video_path="$v" log_dir="$OUT/$name/$c" $extra > /dev/null 2>&1
    f=$(ls -t "$OUT/$name/$c"/*_vision.csv | head -1)
    (cd "$clipdir" && python3 -I ${DRONE_REPO:-/mnt/g/DroneProject}/tools/audit/video_lock_check.py "$f") | awk -v m="$name" -v c="$c" '{printf "%s %s on=%s wrong=%s none=%s\n", m, c, $6, $10, $13}' >> "$OUT/locks.txt"
  done
done
