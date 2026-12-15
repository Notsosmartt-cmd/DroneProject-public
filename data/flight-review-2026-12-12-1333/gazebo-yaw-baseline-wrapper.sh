#!/usr/bin/env bash
set -u
ip link set lo up
out=/mnt/g/DroneProject/data/flight-review-2026-12-12-1333
case_name=${YAW_CASE:-baseline}
bash "$out/gazebo-yaw-isolated.sh" > "$out/gazebo-yaw-$case_name-startup.log" 2>&1 &
sleep 20
YAW_PRIVATE_NET=1 python3 "$out/gazebo_yaw_driver.py" > "$out/gazebo-yaw-$case_name-driver.log" 2>&1
