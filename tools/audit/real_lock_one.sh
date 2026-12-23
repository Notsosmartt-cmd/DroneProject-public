#!/usr/bin/env bash
# one clip through vision_replay, in WSL (called by real_lock.sh)
B=$1; V=$2; O=$3; shift 3
cd ${DRONE_REPO:-/mnt/g/DroneProject}
wh="image_width=960 image_height=1280"; case $V in *IMG_2642*|*IMG_2643*) wh="image_width=1280 image_height=960";; esac
exec "$HOME/build/$B/vision_replay" node/config/sim.conf video_path="$V" log_dir="$O" $wh person_height_m=1.72 "$@"
