---
title: >-
  Finding 138: The follow stands back because it reads the wearer 0.3 m too close
category: projects
tags: [drone, finding, audit]
node: finding
id: 138
number: 138
status: recorded
sources:
  - "conversation"
created: 2026-12-12T01:48:21Z
updated: 2026-12-12T01:48:21Z
summary: >-
  The follow stands back because it reads the wearer 0.3 m too close
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 138: The follow stands back because it reads the wearer 0.3 m too close

*2026-12-11 18:59-20:47, rounds gfn12 to gfn15, at the Pi's speed, barometer drift on, problem F11.*

## What was found

Against Gazebo's true poses the node's follow distance was 0.27 m (GPS) and 0.30 m (no GPS) short, one flight each: 0.12 m is the camera's place ahead of PX4's point, about 0.1 m the camera height reading low, the rest not explained.

| | flights that ran 100 s | mean distance | beyond 3.2 m | nearest |
|---|---|---|---|---|
| GPS, as before | 4 of 4 | 2.80-2.82 m | 15-16% | 1.07-1.12 m |
| GPS, camera offset on | 3 of 3 | 2.69-2.70 m | 13-14% | 0.96-1.01 m |
| GPS, offset on, braking floor 1.42 m | 3 of 3 | 2.75-2.79 m | 13-14% | 1.03-1.07 m |
| no GPS, as before | 4 of 4 | 2.84-2.87 m | 20-27% | 1.04-1.06 m |
| no GPS, offset on | 2 of 3 (one lost at 57 s) | 2.72-2.76 m | 15-20% | 0.89-0.97 m |
| no GPS, offset on, braking floor 1.42 m | 2 of 3 (one lost at 2 s) | 2.78-2.83 m | 19% | 0.99-1.00 m |

The offset alone brings the drone nearer than the owner's 1.0 m mark in most flights, because the braking floor was tuned with the error in it. With both corrected the gain is small (one or two points with GPS). **Not adopted:** `camera_ahead_of_body_m` stays 0.

Five flights of gfn13 were lost to the crash of [[projects/drone/findings/finding-137-the-node-crashed-at-take-off|finding 137]], and four of gfn14 to a stop of WSL (S9).

## Record

- `tools/ground_flow/trail_check.py`; `tools/audit/results/2026-12-10/chain_gfn12/` to `chain_gfn15/`.

## Leads to

[[projects/drone/problems/F11-the-follow-reads-the-wearer-0-3-m|F11]].
