---
title: >-
  GPS for the boundary only, not for position: what PX4 v1.18 supports, what it needs, what is untested, and what the chat excerpt's proposals are worth
category: references
tags: [drone, gps, geofence, px4, ekf2, external-vision, failsafe, boundary, research]
sources:
  - conversation:2026-12-10
  - "local: PX4 v1.18.0 source in WSL (src/modules/navigator, commander, ekf2), read 2026-12-10"
  - https://docs.px4.io/v1.18/en/flying/geofence
  - https://docs.px4.io/main/en/ros/external_position_estimation.html
  - https://docs.px4.io/v1.18/en/computer_vision/visual_inertial_odometry
  - https://docs.px4.io/v1.18/en/computer_vision/collision_prevention
  - https://docs.px4.io/v1.18/en/advanced_config/gnss_degraded_or_denied_flight
  - https://docs.px4.io/v1.18/en/flight_modes/return
  - https://ardupilot.org/copter/docs/smartrtl-mode.html
  - https://mavsdk.mavlink.io/main/en/cpp/api_reference/classmavsdk_1_1_geofence.html
  - https://discuss.px4.io/t/how-to-set-up-ekf-origin-using-mavsdk/37516
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  PX4 v1.18.0 has every piece for a raw-GPS boundary with camera-derived position for control (GF_SOURCE=1, EKF2_GPS_CTRL=0, EKF2_EV_CTRL, a set global origin), but no document or flight report describes the combination; the hard part is the camera position, not the fence. Hold and Return still need a valid global position, Offboard velocity needs a valid local velocity, and PX4's collision prevention does not act on Offboard setpoints.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.65
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# GPS for the boundary only, not for position

> Researched 2026-12-10. **The PX4 statements marked (source) were read directly in the installed v1.18.0 code** (`~/PX4-Autopilot`, the version the simulator runs). The documentation was read by a helper agent through a summarising tool, with long pages cut off; where the helper described PX4 `main` and the installed v1.18.0 differs, v1.18.0 wins and the page says so. Where it fits: [[references/drone-camera-position-vio-on-pi4-for-px4]] (the position source this needs), [[references/drone-monocular-obstacle-avoidance-for-this-build]], GPS reliance in the project: problem S8 and `docs/STAGED_PLAN.md` checkpoint 4.

## Short answer

**Feasible on paper, shown by nothing.** PX4 has a setting for each part, but no document describes the combination and no flight report was found. The boundary check is the easy half. The hard half is a camera-and-IMU position good enough to fly on, which is the plan's checkpoint 4 item 5 and is unproven on this hardware. The plan already has this as its fallback ("otherwise the camera position decides"); the new idea makes it the main path and keeps GPS only for the fence.

## What GPS does and does not do in this project today (checked against the node's code, 2026-12-10)

**Used for, all inside PX4:**
- PX4's position estimate: holding position, the position and velocity the node reads, and therefore Offboard flight, Hold, Return, Land and missions.
- Home and Return: the take-off point is recorded from GPS, and Return flies back to it.
- The geofence: PX4's polygons, planned from the boundary file for checkpoint 2.
- Routes and search points (checkpoints 2, 3 and 6): flown as GPS waypoints or position setpoints.
- Height: mixed with the barometer.
- In simulation only, the node's `start_at_home` option flies back over the take-off point by its GPS coordinates.

**Not used for:**
- **Finding or following the person:** the camera does that (detector, shirt check, tracker), and the follow distance comes from the picture's geometry, not from GPS. The node sends velocity in PX4's local frame. No GPS on the person, and no PX4 Follow Target mode (that mode is GPS-driven).
- **Avoiding trunks or obstacles:** a few metres of error under trees is far too coarse. That has to come from the camera, at checkpoints 4 and 5.
- **Precise height near the ground:** problem F4 looks at height from the picture.
- **Anything indoors.**

Under trees GPS may weaken. Checkpoint 4 decides whether flight there stays on GPS, moves to a camera position estimate (the SLAM proposal) with GPS kept for the fence only, or stays where GPS holds.

## Can a camera-plus-IMU estimate take over every other GPS job? (inference from the PX4 source read, 2026-12-10)

Mostly yes in PX4's plumbing; the limit is drift.

| GPS job | Taken over how | What is lost |
|---|---|---|
| Position hold, Offboard, the node's position and velocity | the estimator sends `ODOMETRY` to PX4 at 30 to 50 Hz, `EKF2_EV_CTRL` on, `EKF2_GPS_CTRL` 0; EKF2 then gives local position and velocity from it | holds where the estimate thinks it is, which drifts slowly |
| Hold, Return, Land, missions (need a global position) | set a global origin once (`SET_GPS_GLOBAL_ORIGIN`, for example from the GPS fix at take-off); EKF2 then turns local position into latitude and longitude | the global position drifts with the estimate |
| Home and Return | home is recorded in that frame at take-off; Return flies to it | the drone returns to where it thinks home is: off by the drift (about 1.7% of the path at the proposed gate) |
| Routes and search points | missions in latitude and longitude through the origin, or the node sends local setpoints | the points shift with drift; their spacing stays right |
| Height | the barometer stays the height reference (`EKF2_HGT_REF`); the estimate adds vertical velocity | nothing new |
| Fence first-position catch | the set origin gives the global position the fence check waits for | none |

**What camera-plus-IMU cannot give:** a fix that stops drift (only loop closure partly does), tracking in blur, darkness, blank sky or water, and a quick start (it needs some motion to initialise). Fail-safes then rest on the node's quality monitor and the pilot (SLAM proposal step 3).

**A middle option to test as well:** keep GPS in the estimator but fuse only the camera estimate's velocity, so GPS still pins down slow drift and the camera smooths the noise under trees. PX4's docs warn that mixing the two can confuse the estimator if they disagree; Gazebo with the under-trees GPS preset can show which is better.

## The pieces, and what each needs

| Part | Setting and what v1.18.0 does |
|---|---|
| Fence from raw GPS | `GF_SOURCE` = 1 uses the GPS fix directly; its text says this "makes sure that there is no dependence on the position estimator". Polygons and circles are uploaded as fence items (QGroundControl Plan view, or MAVSDK's Geofence plugin); fences apply in all modes; a fence that does not contain home is rejected. `GF_SOURCE` is not shown on QGroundControl's safety page, so set it as a plain parameter. |
| **Catch in the fence check (source)** | The navigator checks the fence every 200 ms, but sets `position_valid` from the **global position's** timestamp for both sources. With the GPS source the raw fix supplies the coordinates, yet the check still does nothing until a global position has been published at least once. The helper's reading of `main` adds a GPS fix-type and age test and says an invalid source flags no breach. |
| Stop GPS steering the estimate | `EKF2_GPS_CTRL` = 0 (bits: lon/lat, altitude, 3D velocity, dual-antenna heading; default 7). |
| Feed the camera position | `EKF2_EV_CTRL` (bits: horizontal position, vertical position, 3D velocity, yaw; default 0), through `ODOMETRY` (the only message that can carry velocity) or `VISION_POSITION_ESTIMATE`, at 30 to 50 Hz, with the capture delay in `EKF2_EV_DELAY` and a `reset_counter`. MAVSDK's mocap odometry carries the reset counter and a quality value. |
| Keep Hold and Return alive | For a multicopter, Hold and Return need a valid **global and local** position, and Return also a home point (source). EKF2 publishes a global position when its origin is valid and its yaw is aligned, and `lat_lon_valid` is "origin set and local position valid" (source). **So vision position plus an origin is enough; GPS fusion is not needed.** The origin comes from a GPS fix or from the `SET_GPS_GLOBAL_ORIGIN` / `DO_SET_GLOBAL_ORIGIN` command (source). Home is taken from the global position when valid, and from the raw GPS fix only if `EKF2_GPS_CTRL` has both horizontal and altitude bits set (source). MAVSDK has no dedicated call for the origin; a 2024 forum thread reports the passthrough attempt failing in simulation, unresolved, possibly because the wrong message was packed. |
| Offboard (the node's mode) | Offboard velocity control needs a valid **local velocity**, position control a valid local position; attitude, acceleration and body-rate control need only attitude (source). The node sends body-frame velocity and yaw rate, so it needs the velocity estimate. |
| If a mode cannot run | Position falls back to Altitude, then Stabilized; if the intended mode still cannot run, to Return (source). |
| Braking | PX4's collision prevention is called from the manual Position-mode stick path only (source); the docs describe Position mode with acceleration-based stick control and call the companion `OBSTACLE_DISTANCE` path untested. **It does not act on the node's Offboard setpoints, so braking for trunks has to be done by the node.** |

## Risks and what is untested

- **No PX4 page describes vision-only flight with no GPS.** The VIO page's only statement on both sources together is that when they disagree "it will confuse the EKF" and vision velocity is more reliable. The GNSS-degraded page is marked experimental. (Not wanted here anyway: GPS fusion would be off.)
- **If the vision estimate stops,** EKF2 stops fusing vision after a timeout and dead-reckons. The position goes invalid, Hold and Return cannot run, and the fence's action cannot help; the plan's hand-back to the pilot stays the safety net (inference).
- **GPS noise against the fence margin.** Under trees the simulation preset gives 4.5 to 5.5 m rms (worst 10.5 m), from the low ends of a phone study, an estimate ([[references/drone-forest-simulation-and-gps]]). A boundary check tolerates this better than control does, but the polygon must be set in by roughly that error plus the stopping distance. The forest area's narrow neck cannot take a 5 m inset (inference), so the fence there is the outer region and staying in the neck is the camera's job.
- **Not found:** breach prediction (`GF_PREDICT`), any statement about Offboard and the fence beyond "all modes", and what Return does when it cannot run.

## The chat excerpt's proposals, assessed

| Proposal | Verdict here | Why |
|---|---|---|
| Odometry geofence: a box or cylinder from the launch point; stop, hover or turn back at the edge | Feasible, in the node | PX4's fence is latitude-longitude polygons; a local box needs only the local position. The node already has speed caps, lost-target timers and a hand-back; the action goes through setpoints or the Offboard-loss failsafe |
| Drift buffer of 5 to 10% of distance flown | Conservative but sensible | Good VIO is about 0.4 to 3% and bad runs 6 to 11%; no percentage covers divergence ([[references/drone-camera-position-vio-on-pi4-for-px4]]) |
| Stored lidar or 3D map to reset drift | Not for this build | Needs a lidar; camera place recognition under trees matched 94% dry against dry but 30% at night, with no Pi 4 timing |
| Downward rangefinder for canopy floors and ceilings | Out of the sensor rule | The build's own height-from-picture (problem F4, finding 84) is the camera version |
| Signal-strength tether | Not supported | The PX4 and ArduPilot pages read describe radio loss as a timeout and show no RSSI failsafe (not exhaustive); sources say orientation and multipath dominate RSSI |
| UWB beacons around the area | Out: added hardware | About $44 to $52 a board (search summary), 5 to 10 cm vendor accuracy, surveyed anchors; ArduPilot documents Marvelmind, no PX4 guide found |
| Lost-target timeouts | Already built | 0.5 s zero velocity, 3 s stop streaming so PX4's Offboard-loss failsafe runs (`docs/STAGED_PLAN.md:171`) |
| Breadcrumb return along the flown path | Not in PX4 | PX4's Return types never retrace a flown path; ArduPilot's SmartRTL does, but needs a good position estimate. Here it would be a node feature replaying recorded local positions (inference) and needs a valid local position |

## What can be tested without hardware (inference)

In the Gazebo simulator: set `EKF2_GPS_CTRL` 0, `EKF2_EV_CTRL` on and `GF_SOURCE` 1; send the simulator's true odometry from the node as the vision input with added noise, delay and drift; use the patched PX4 copy's under-trees GPS error preset as the boundary GPS ([[references/drone-forest-simulation-and-gps]]; `docs/SIM_SETUP.md`, Phase 10 step 6). Check that Hold and Return stay available, that the fence trips on a raw-GPS breach and not before the first global position, that the origin command works through MAVSDK, and that the follow still works. That is the unflown part of problem S8; the real test of camera position needs the camera.

## History

- 2026-12-10: page made from the research session on boundary-only GPS and monocular obstacle sensing.
