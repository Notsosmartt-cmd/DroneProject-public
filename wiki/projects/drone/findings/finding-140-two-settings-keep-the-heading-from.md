---
title: >-
  Finding 140: Two settings keep the heading from swinging when GPS is off
category: projects
tags: [drone, finding, audit]
node: finding
id: 140
number: 140
status: recorded
sources:
  - "conversation"
created: 2026-12-12T02:21:22Z
updated: 2026-12-12T02:21:22Z
summary: >-
  Two settings keep the heading from swinging when GPS is off
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 140: Two settings keep the heading from swinging when GPS is off

*2026-12-11 20:48-21:19, round gfn16, problem F12; follows [[projects/drone/findings/finding-139-with-gps-off-a-heading-swing|finding 139]]. At the Pi's speed, GPS off, `EKF2_EV_DELAY` 60 ms, 40 s of follow each.*

## What was found

| | flights | largest heading error in the first 12 s | past 11 degrees | lost at the start |
|---|---|---|---|---|
| as before (the 16 flights with the same delay, finding 139) | 16 | 22.6 degrees | 5 | 1 |
| compass corrects the heading only (`EKF2_MAG_TYPE` 1) | 5 | 9.9 degrees | 0 | 0 |
| ground-flow speed trusted less (`gf_velocity_sd` 0.3, was 0.05) | 5 | 10.4 degrees | 0 | 0 |

- Neither made the follow worse: in band 78-83% with the compass setting, 77-79% with the other.
- With the compass setting the heading mostly settles back to the 4-6 degrees it starts with; with the other it stays at about 10.
- **Not proven yet.** Five flights each is few for a fault that lost 1 flight in 16: together 0 of 10 past 11 degrees against 5 of 16 would come up by luck about 1 time in 15.

## Record

- WSL `~/node_logs/chain_20261210_gfn16/` and PX4's logs matched by time; sets `gfn_maghdg_*` and `gfn_sd3_*` in `tools/chain_gazebo_leg.sh`.

## Leads to

Ten full flights with the compass setting before it joins the ground-flow setup. [[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]].
