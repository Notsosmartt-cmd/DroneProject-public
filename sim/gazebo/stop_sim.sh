#!/usr/bin/env bash
# Stop a PX4 SITL run and the Gazebo processes PX4 started.
# Matches only PX4's own Gazebo command lines ("gz sim --verbose..." server, "gz sim -g" window),
# so a Gazebo window opened by hand from the Start menu is left alone.
pkill -INT -x px4 && sleep 3
pkill -f "[b]aro_relay.py --world" ; pkill -f "[v]oltage.py --variant"
for p in $(pgrep -f '^gz sim (--verbose|-g)'); do kill "$p" 2>/dev/null; done
sleep 2
for p in $(pgrep -f '^gz sim (--verbose|-g)'); do kill -9 "$p" 2>/dev/null; done
sleep 1
pgrep -af '^gz sim|bin/px4' || echo "stopped"
