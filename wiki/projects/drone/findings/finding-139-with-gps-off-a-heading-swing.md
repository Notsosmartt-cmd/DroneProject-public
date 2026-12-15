---
title: >-
  Finding 139: With GPS off a heading swing at set-off loses the wearer
category: projects
tags: [drone, finding, audit]
node: finding
id: 139
number: 139
status: recorded
sources:
  - "conversation"
created: 2026-12-12T01:48:22Z
updated: 2026-12-12T01:48:22Z
summary: >-
  With GPS off a heading swing at set-off loses the wearer
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 139: With GPS off a heading swing at set-off loses the wearer

*2026-12-11, PX4's own logs of rounds gfn9 to gfn15 against Gazebo's true heading, problem F12.*

## What was found

- With GPS off, the heading error in the first 12 s of the follow went past 20 degrees in 7 of 24 flights; 3 of those 7 lost the wearer within 3 s. None of the other 17 was lost at the start (one was lost at 57 s).
- With GPS on (11 flights) it never passed 7 degrees, and none was lost.
- Every flight starts 3-7 degrees off in the hover. GPS pulls that to 1-2 degrees once the drone moves; without GPS it settles back to about 7.
- The swing was smaller in the flights with `EKF2_EV_DELAY` 60 ms (2 of 16 past 20 degrees) than in those without (5 of 8).

## Record

- PX4 logs in WSL `~/PX4-Autopilot/build/px4_sitl_default/rootfs/log/`, matched to the rounds by time; printed in the session.

## Leads to

[[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]], [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
