---
title: >-
  Finding 282: With the turn corrected the follow without GPS is good in 23 of 24 flights in Gazebo
category: projects
tags: [drone, finding, audit]
node: finding
id: 282
number: 282
status: recorded
sources:
  - "conversation"
created: 2026-12-20T19:30:48Z
updated: 2026-12-20T19:30:48Z
summary: >-
  With the turn corrected the follow without GPS is good in 23 of 24 flights in Gazebo
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 282: With the turn corrected the follow without GPS is good in 23 of 24 flights in Gazebo

*2026-12-20, 13:57 to 14:27, set `nogps4`: take-off and hover with GPS, none from 2 s after Follow on, landing included; the compass put right ([[projects/drone/findings/finding-278-the-simulated-compass-read-a-quarter|finding 278]]). Problem [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].*

## What was found

The ground speed as it did best on the real follow's video ([[projects/drone/findings/finding-277-without-gps-on-the-real-follows|finding 277]]): the turn between two pictures corrected, 0.2 s between them, each reading sent as certain as its fit was good. Against `nogps2`, the same 24 cases with the ground speed as it was:

| | nogps2 | nogps4 |
|---|---|---|
| Rehearsal walks | 12 of 12 | 12 of 12 |
| Crouches and walls | 4 of 4 | 4 of 4 |
| Turning walks | 5 of 8 | 7 of 8 |
| **All** | **21 of 24** | **23 of 24** |
| Ground speed's own error, rehearsal walks, middle | 0.060 m/s | 0.020 |
| Autopilot's speed error, middle (worst flight) | 0.035 (0.110) | 0.016 (0.025) |
| Heading off at most, middle (worst flight) | 6.7 degrees (15.0) | 1.4 (13.1) |

The same eight turning walks with GPS, the old compass and the released program (`walk53`): 7 of 8. Two flights more of 24 can be luck; the smaller errors are not.

## What was tried beside it and not adopted

- **The distance by the torso's length** ([[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]]), fast simulator, the real flights' speed errors, the same seeds. From the side and only while the feet cannot be trusted: no change with GPS; without GPS crouches and walls about 8 points better, turning walks about 6 worse. Everywhere or always from the side: worse.
- **Correcting the lens's turn of 5 degrees** ([[projects/drone/problems/F14-the-camera-looks-a-little-left-of|F14]]) does more: crouches and walls 51% to 86% with flight 40's error. Being flown in Gazebo (`nogps5_untold`, `nogps5_told`).

**The lens turned 5 degrees left, as the real one seems to be** (sets `nogps5_untold`, `nogps5_told`, 15:00 to 15:54; the 16 rehearsal walks, crouches and walls of nogps4, the simulated camera turned with `camera_yaw` -5):

| | Program not told (as on the drone) | Told (`camera_yaw_deg` -5) |
|---|---|---|
| Rehearsal walks | 12 of 12 | 12 of 12 |
| Crouches and walls | 4 of 4 | 4 of 4 |
| Believed place off the true one at most, middle | 1.73 m / 1.77 m | 0.32 m / 0.48 m |

In Gazebo the follow holds either way: its ground speed is 0.02 to 0.05 m/s off and the drone keeps turning to the wearer. With the real flights' errors the fast simulator showed the cost (crouches and walls 51% to 86%, F9). So `camera_yaw_deg` about -5 is cheap and right in direction; the angle wants measuring on the bench before it goes on the drone.

**Also flown and now superseded:** `nogps3_sure` and `nogps3_loose` (each reading as certain as its fit, or all 0.3 m/s uncertain; the old ground speed): 12 of 12 each.

## Limits

Gazebo's pictures are kinder than real ones: the ground speed was 0.17 to 0.27 m/s off on the real videos, here 0.02. Not on the drone.

## Record

Branch `ground-speed`, build `shirt_node_flow2`; `tools/ground_flow/no_gps_check.py nogps4`.
