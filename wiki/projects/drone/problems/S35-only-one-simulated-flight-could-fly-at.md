---
title: >-
  S35: Only one simulated flight could fly at a time
category: projects
tags: [drone, problem, simulator]
node: problem
id: S35
area: simulator
status: in-progress
track: software
found_in: R042
sources:
  - "conversation"
created: 2026-12-19T03:58:14Z
updated: 2026-12-19T03:58:14Z
summary: >-
  The flight scripts share ports, PX4's settings folder, a world file and a stop command that ends every simulator; a flight needs about 4 of 32 threads, so several fit when each has a room of its own (tools/sim_room.sh)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# S35: Only one simulated flight could fly at a time

## Problem and evidence

Asked by the owner on 2026-12-18: why one at a time, and how many could fly together. Round R042 has 78 flights, 3 to 4 hours one after another.

The computer is not the limit. One straight-line or crouch flight in the air (22:56, set low15) takes about 4 of the 32 threads and 1 GB: the node 2.7 threads, Gazebo 0.8, PX4 0.3, the helpers 0.2; the AMD card draws at about 5%. The whole PC stood at 12 to 31% with that flight and a training run.

The scripts are. Everything a flight uses has one fixed name:

- the ports 14540 (the node), 18570 (the radio) and 15551 (the true positions), and the Gazebo partition `px4sim`;
- PX4's settings and log folder (`build/px4_sitl_default/rootfs`), which `takeoff_case.py` saves and puts back;
- `sim/gazebo/worlds/takeoff_case.sdf`, written anew for each flight, and the camera and config files `flight_profile.py --sync` rewrites at every start;
- `stop_sim.sh`, which ends every PX4 and Gazebo there is, and the checks that refuse to start beside another.

A real limit stays: the node goes by the real clock, so too many flights at once would disturb each other (one fell to 7.7 pictures a second beside a replay of 13 threads and a training run; 13.5 are needed).

## Fix

`tools/sim_room.sh`: each flight in Linux namespaces of its own (processes, network, mounts), with a throw-away layer over the home folder and private copies of `sim/gazebo` and `node/config`. The flight scripts are unchanged, and everything left in a room ends with it. `tools/pair_rooms.sh` flies R042's parts in rooms, several at a time, in one turn of the gazebo lane. Not for flights with the real Pi or with QGroundControl: a room has no way out.

## Test and pass mark

Flights of `line14` again in rooms at the same time, three, then four: every one steady by `tools/one_button/steady.py` (at least 13.5 pictures a second, no wait over 0.5 s) and judged as it was alone. The largest number that passes is used.

## History

- 2026-12-18, 22:57: built; without a simulator a room shows its own processes and ports, can be written to, and leaves nothing in the real folders.
