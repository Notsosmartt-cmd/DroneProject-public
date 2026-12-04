#!/usr/bin/env bash
# Put the Gazebo window's camera behind the drone and keep it there as the drone turns (a chase camera),
# so forward on the screen is the drone's forward.
#
#   bash sim/gazebo/chase_cam.sh [behind_m] [above_m]     # defaults 4 and 1.5
#   bash sim/gazebo/chase_cam.sh --wait                   # wait for the drone and the window first (run_sim.sh uses this)
#   Press Esc in the Gazebo window to stop following; run this again to resume.
#
# Gazebo Harmonic's CameraTracking plugin (gz-gui 8) follows in the drone's own frame: the camera turns with yaw,
# and also rises and falls a little as the drone pitches and rolls. track_pgain sets how quickly the camera's
# position catches up and follow_pgain how quickly it turns (the plugin swaps the two names in FOLLOW mode).
set -uo pipefail
export GZ_PARTITION=${GZ_PARTITION:-px4sim}
MODEL_NAME=${CHASE_MODEL:-x500_mono_cam_0}

WAIT=0
if [ "${1:-}" = "--wait" ]; then WAIT=1; shift; fi
BEHIND=${1:-4}
ABOVE=${2:-1.5}

if [ "$WAIT" = 1 ]; then
  for _ in $(seq 1 120); do  # the drone appears once PX4 has started; the window listens on /gui/track
    topics=$(gz topic -l 2>/dev/null)
    echo "$topics" | grep -q "/model/$MODEL_NAME/" && echo "$topics" | grep -q "^/gui/" && break
    sleep 2
  done
  sleep 3
fi

gz topic -t /gui/track -m gz.msgs.CameraTrack \
  -p "track_mode: FOLLOW, follow_target: {name: \"$MODEL_NAME\"}, follow_offset: {x: -$BEHIND, y: 0, z: $ABOVE}, follow_pgain: 0.2, track_pgain: 0.2"
echo "Gazebo camera following $MODEL_NAME from ${BEHIND} m behind, ${ABOVE} m up."
