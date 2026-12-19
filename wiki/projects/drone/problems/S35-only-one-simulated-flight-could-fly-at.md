---
title: >-
  S35: Only one simulated flight could fly at a time
category: projects
tags: [drone, problem, simulator]
node: problem
id: S35
area: simulator
status: dropped
track: software
found_in: R042
sources:
  - "conversation"
created: 2026-12-19T03:58:14Z
updated: 2026-12-19T03:59:11Z
summary: >-
  Found and built a second time within minutes of S34, which is the one in use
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

[[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]: the same fix, built by the session that flies the take-offs a few minutes earlier (`tools/sim_slot.sh`, `tools/one_button/takeoff_slots.py`), with a check of the simulator's speed and a number of slots that adjusts itself. This page's own version was removed before it flew.

## Test and pass mark

[[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]'s.

## History

- 2026-12-18, 22:57: built; without a simulator a room shows its own processes and ports, can be written to, and leaves nothing in the real folders.
- 2026-12-18, 22:58: dropped for [[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]; round R042 flies in its slots.
