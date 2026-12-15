---
title: >-
  Finding 145: The early losses are the tracker giving the wearer a new number
category: projects
tags: [drone, finding, audit]
node: finding
id: 145
number: 145
status: recorded
sources:
  - "conversation"
created: 2026-12-12T04:21:17Z
updated: 2026-12-12T04:21:17Z
summary: >-
  The early losses are the tracker giving the wearer a new number
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 145: The early losses are the tracker giving the wearer a new number

*2026-12-11 23:16, read frame by frame with `tools/audit/flight_window.py` from saved flights; problems F9, F12 and F13.*

## What was found

The flights that lost the wearer within a few seconds of setting off did not lose them in the picture: the detector found them in nearly every frame. The tracker gave them a new number and the lock stayed on the old one, which had no box any more. The new one was seen from behind, where the shirt check says "can't tell", so it did not earn the lock in the 3 seconds before the node stops.

Two ways there:

- **A box that jumps sideways** (GPS on, 1.8 m up, 3.0 m behind, lost after 1.7 s): at 8-9 m the detected box is about 70 px wide and its middle jumps by 30 px or more. One jump made the tracker expect the wearer further right; the next box was 60 px away and did not overlap enough.
- **A wrong turn correction** (GPS off, lost after 3 s): when PX4's heading swings ([[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]]) the node shifts every box for a turn the drone did not make. All boxes moved about 50 px right in one frame while the wearer moved left. This is how the heading swing of [[projects/drone/findings/finding-139-with-gps-off-a-heading-swing|finding 139]] loses the wearer.

The same is seen in the early losses of rounds gfn15 and cam2 (there partly because the tilted camera cut the head off). The losses at about 1 m or nearer are different: the wearer is leaving the picture.

## The fix

`tracker_first_miss_gate_h` (0.4; off by default): a track that had a box until now and overlaps none takes the one free box within 0.4 of its height and of about the same height, before that box gets a number of its own. Two candidates: neither is taken. Test: `tracker_keeps_the_number_when_a_box_jumps_sideways`. Being flown in round grid2; checked against the test videos for people being mixed up.

## A correction to finding 143

Its "nearest" stopped at the loss. Followed to the end of each log, two of the three flights at the present goal (2.0 m up, 2.5 m behind, the camera as mounted) came within **0.26 m and 0.15 m** of the wearer, and the 1.6 m flight that was lost at 42 s came within 1.04 m. The scores now count to the end (`nearest_any_m`).

## Record

- `sim/flights/places/grid1_old_tracker/`, `cam4_gps_off_compass/`, `cam2/`, `cam3/`, `gfn12/` to `gfn16/` (the flights' logs, copied from WSL).

## Leads to

[[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]], [[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]], [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
