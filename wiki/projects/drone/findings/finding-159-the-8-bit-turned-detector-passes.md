---
title: >-
  Finding 159: The 8-bit turned detector passes through the camera's look and on the real footage
category: projects
tags: [drone, finding, audit]
node: finding
id: 159
number: 159
status: recorded
sources:
  - "conversation"
created: 2026-12-12T17:43:22Z
updated: 2026-12-12T17:43:22Z
summary: >-
  The 8-bit turned detector passes through the camera's look and on the real footage
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 159: The 8-bit turned detector passes through the camera's look and on the real footage

*2026-12-12 12:00-12:40, on the PC with the chip's 8-bit models. Step 7 of [[projects/drone/plan/turned-detector]]: every picture is passed through the real camera's measured look (`tools/camera_look.py`) first.*

## What was measured

| Pictures | Light | Turned, sideways: found / false per 100 | Stock, upright: found / false per 100 |
|---|---|---|---|
| The owner's real footage of 2026-12-03 (test only): 127 with the wearer, 80 with nobody | day | 98.4% / 0 | 96.9% / 0 |
| Rendered close-follow clips, 160 | day (gain 1) | 100% / 2.5 | 100% / 7.5 |
| The same 160 | dim (gain 16) | 100% / 3.8 | not run |
| Gazebo's pictures: 256 from five recorded follows over five grounds, the wearer 1-8 m away (added 16:50) | day | 100% / 2.0 | 100% / 1.2 |
| The same 256 | dim (gain 16) | 100% / 2.3 | not run |

The marks (within 5 points of the stock one, at least 90%) are passed. The differences between the two detectors are 2 pictures of 127 and 8 boxes in 160: too few to rank them.

## What this does not show

- The real footage is phone video through a window, not this camera; the look is added to it.
- The look has no motion blur, no lens bend and no sun flare.

## Record

- `tools/audit/results/2026-12-12/turned_detector_look_real.json`, `_day.json`, `_dim.json`, `_gazebo_day.json`, `_gazebo_dim.json`.

## Leads to

[[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]: the detector is ready for the Pi's settings once the rolled follow has flown.
