#!/usr/bin/env bash
# One simulated flight in a room of its own inside Ubuntu, so that several can fly at once (wiki problem S35). Run as root in WSL:
#   wsl -d Ubuntu-24.04 -u root bash /mnt/g/DroneProject/tools/sim_room.sh NAME COMMAND [ARGS ...]      the command runs as the ordinary user
# The flight scripts are unchanged; what they share is private in the room:
#   processes   stop_sim.sh and every pkill reach only this room's; all of them end with the room
#   network     PX4's ports (14540, 18570, 15551) and Gazebo's messages stay inside; there is no way out (no QGroundControl, no Pi)
#   home        PX4's settings, build folders and logs: a layer over the real home folder, thrown away at the end
#   the repo    private copies of sim/gazebo (takeoff_case.py writes its world there, flight_profile.py --sync the camera) and node/config
# Kept: whatever is written elsewhere in the repo (sim/flights/...), and ~/node_logs, which is ~/node_logs/rooms/NAME outside.
set -eu
if [ "${1:-}" != _in ]; then
  NAME=$1; shift; [[ $NAME =~ ^[a-z0-9_]+$ ]] || { echo "room name: small letters, digits and _"; exit 2; }
  D=/var/tmp/sim_rooms/$NAME; [ ! -e "$D" ] || { grep -q " $D/" /proc/mounts && { echo "room $NAME is in use"; exit 3; }; rm -rf "$D"; }
  L=/home/user/node_logs/rooms/$NAME; mkdir -p "$D/up" "$D/work" "$D/tmp" "$D/logs" "$D/repo" "$L"
  cp -r /mnt/g/DroneProject/sim/gazebo "$D/repo/gazebo"; cp -r /mnt/g/DroneProject/node/config "$D/repo/config"
  chown -R user:user "$D/up" "$D/tmp" "$D/repo"; chown user:user /home/user/node_logs/rooms "$L"; chmod 750 "$D/up"; chmod 1777 "$D/tmp"
  rc=0; unshare --pid --net --mount --ipc --uts --fork --kill-child --mount-proc bash "$0" _in "$D" "$L" "$@" || rc=$?
  rm -rf "$D"; exit $rc
fi
D=$2; L=$3; shift 3
ip link set lo up; ip link set lo multicast on; ip route add 224.0.0.0/4 dev lo
mount --bind "$L" "$D/logs"
mount -t overlay overlay -o "lowerdir=/home/user,upperdir=$D/up,workdir=$D/work" /home/user
mount --bind "$D/logs" /home/user/node_logs; mount --bind "$D/repo/gazebo" /mnt/g/DroneProject/sim/gazebo; mount --bind "$D/repo/config" /mnt/g/DroneProject/node/config
mount --bind "$D/tmp" /tmp
cd /home/user
runuser -u user -- env -i HOME=/home/user USER=user LOGNAME=user LANG=C.UTF-8 TERM=dumb GZ_IP=127.0.0.1 PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/lib/wsl/lib "$@"
