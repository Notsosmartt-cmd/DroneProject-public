---
title: >-
  Finding 163: The follow flies as well with the camera on its side
category: projects
tags: [drone, finding, audit]
node: finding
id: 163
number: 163
status: recorded
sources:
  - "conversation"
created: 2026-12-12T20:50:08Z
updated: 2026-12-12T20:50:08Z
summary: >-
  The follow flies as well with the camera on its side
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 163: The follow flies as well with the camera on its side

*2026-12-12 15:18-15:49, round `rolled`: the mounted camera (22 degrees down), 2.0 m up, 2.5 m behind, 100 s each, a look every 0.07 s and 0.15 s late (the camera chip's speed). Every simulated picture is turned to what the rolled sensor gives (`camera_sim_roll`), and the node turns boxes and cut-outs back (`camera_roll_deg = 90`). Compared with round `chip14`, the same without the roll. Problem F10, test 3.*

## What was measured

| | Flights that lasted | Nearest, worst | In band |
|---|---|---|---|
| On its side, with GPS | 3 of 3 | 1.09 m | 77%, 77%, 79% |
| On its side, without GPS | 3 of 3 | 1.03 m | 74%, 75%, 74% |
| Upright, with GPS | 4 of 4 | 1.08 m | 78% (mean) |
| Upright, without GPS | 4 of 4 | 1.01 m | 74% (mean) |

## What this does not show

- The node's own upright detector was used on the piece turned back; the chip's turned 8-bit detector is scored on pictures only (findings 158 and 159), not in a flight.
- Box placing on a real person in front of the real camera is still not seen ([[projects/drone/problems/H11-tests-still-owed-on-the-physical-pi|H11]]).

## Record

- `sim/flights/places/rolled/`, `tools/audit/results/follow_places/rolled.csv`.

## Leads to

[[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]] is done. `node/config/bench.conf` (the drone's file) now has the mounted camera and the chip's detector: `frame_source = camera`, `detector = camera`, the turned network, 14 pictures a second, `camera_roll_deg = 90`, 960 x 1280, 22 degrees; written by `tools/flight_profile.py --sync` from `camera_as_built`. The Pi gets it at the next `tools/pi_node_sync.sh`.
