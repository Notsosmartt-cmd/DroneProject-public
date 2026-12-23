#!/usr/bin/env bash
# One simulated flight in a world of its own, so that several run at once (problem S34). Inside Ubuntu, as root:
#   wsl -d Ubuntu-24.04 -u root -- bash /mnt/g/DroneProject/tools/sim_slot.sh [--keep DIR]... SLOT COMMAND [ARGS ...]
# The command runs as the ordinary user and sees
#   - a network of its own with only the loopback: the same port numbers in every slot, no need to change any script;
#   - processes of its own: stop_sim.sh, pkill and pgrep reach nothing outside, and all that is left ends with the command;
#   - a home folder on which all it writes lands in a layer of the slot's, thrown away at the next start: PX4's settings, logs, sockets;
#     --keep DIR (under the home folder): written for real. /tmp, the Gazebo world and camera files and node/config are the slot's own copies too.
# So: copy what is to be kept out to /mnt/g (takeoff_case.py does). No internet, no Pi, no QGroundControl from inside.
# To end one early: pkill -f 'sim_slot.sh SLOT ' as root.
# From outside everything in a slot can still be seen and killed: never start a flight without a slot beside flights in slots.
set -eu
KEEP=()
while [ "${1:-}" = --keep ]; do KEEP+=("$2"); shift 2; done
SLOT=$1; shift
USER_=user HOME_=/home/user REPO=${DRONE_REPO:-/mnt/g/DroneProject} D=/var/tmp/sim_slots/$SLOT
case $SLOT in ''|*[!A-Za-z0-9_-]*) echo "a slot is named with letters and digits" >&2; exit 2;; esac
[ "$(id -u)" = 0 ] || { echo "run as root: wsl -d Ubuntu-24.04 -u root -- bash $0" >&2; exit 2; }
if [ "${SIM_SLOT_IN:-}" != "$SLOT" ]; then
  mkdir -p /var/tmp/sim_slots; exec 9> "/var/tmp/sim_slots/$SLOT.lock"
  flock -n 9 || { echo "slot $SLOT is in use" >&2; exit 3; }
  # a flight whose caller on Windows was ended lives on (walk38, 2026-12-18): what is left of this slot's is ended first. unshare itself
  # ignores a plain kill; with -9 all inside ends with it
  pkill -9 -f "^unshare .*sim_slot.sh (--keep [^ ]+ )*$SLOT " && sleep 1
  rm -rf "$D"; mkdir -p "$D/up" "$D/work"; chown "$USER_:$USER_" "$D/up"
  args=(); for k in "${KEEP[@]}"; do args+=(--keep "$k"); done
  code=0
  trap 'kill -9 $child 2>/dev/null; exit 143' TERM INT HUP
  SIM_SLOT_IN=$SLOT unshare --net --ipc --pid --fork --kill-child --mount --mount-proc --propagation private -- bash "$0" "${args[@]}" "$SLOT" "$@" 9>&- &
  child=$!
  wait $child || code=$?
  rm -rf "$D"
  exit $code
fi
ip link set lo up multicast on; ip route add 224.0.0.0/4 dev lo
i=0; for k in "${KEEP[@]}"; do i=$((i+1)); install -d -o $USER_ -g $USER_ "$k"; mkdir -p "/run/sim_keep_$SLOT/$i"; mount --bind "$k" "/run/sim_keep_$SLOT/$i"; done
# what run_sim.sh and the flight scripts write into the project: the world made for the case, the camera as tilted or turned for it
# (and the program's settings, which flight_profile.py --sync rewrites for a tilted camera)
OWN=(sim/gazebo/worlds sim/gazebo/camera_models sim/gazebo/camera_models_asbuilt sim/gazebo/camera_models_noisy node/config)
for k in "${OWN[@]}"; do
  [ ! -d "$REPO/$k" ] || { mkdir -p "$D/own/$k"; cp -r "$REPO/$k/." "$D/own/$k/"; }
done
chown -R $USER_:$USER_ "$D/own"
mount -t overlay overlay -o "lowerdir=$HOME_,upperdir=$D/up,workdir=$D/work" $HOME_
i=0; for k in "${KEEP[@]}"; do i=$((i+1)); mount --bind "/run/sim_keep_$SLOT/$i" "$k"; done
for k in "${OWN[@]}"; do [ ! -d "$D/own/$k" ] || mount --bind "$D/own/$k" "$REPO/$k"; done
mount -t tmpfs -o mode=1777 tmpfs /tmp; mkdir -m 1777 /tmp/.X11-unix
[ ! -d /mnt/wslg/.X11-unix ] || mount --bind /mnt/wslg/.X11-unix /tmp/.X11-unix
mount -t tmpfs -o mode=1777 tmpfs /dev/shm
cd "$REPO"
# not exec: this shell stays the slot's first process, as root. The change of user takes away the kernel's "end with your parent", and what
# was inside lived on when the slot was ended (2026-12-18)
setpriv --reuid=$USER_ --regid=$USER_ --init-groups env -u SIM_SLOT_IN HOME=$HOME_ USER=$USER_ LOGNAME=$USER_ SHELL=/bin/bash SIM_SLOT="$SLOT" GZ_IP=127.0.0.1 \
  DISPLAY=:0 WAYLAND_DISPLAY=wayland-0 XDG_RUNTIME_DIR=/run/user/1000/ PATH="$HOME_/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/lib/wsl/lib" "$@" || exit $?
exit 0
