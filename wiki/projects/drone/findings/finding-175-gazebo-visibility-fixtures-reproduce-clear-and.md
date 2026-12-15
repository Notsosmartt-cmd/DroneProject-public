---
title: >-
  Finding 175: Gazebo visibility fixtures reproduce clear and obstructed views
category: projects
tags: [drone, finding, audit]
node: finding
id: 175
number: 175
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:39:00Z
updated: 2026-12-13T04:39:00Z
summary: >-
  Gazebo visibility fixtures reproduce clear and obstructed views
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 175: Gazebo visibility fixtures reproduce clear and obstructed views

## What was found

Matched fixed-camera images showed the actor clear at 20.752 s, partly hidden at 21.752 s, fully behind the post at 22.252 s, partly visible again at 22.752 s and clear at 23.752 s. The rail covered the torso during the middle three observations. The actor's shadow remained visible behind the post. The target-absent scene had no person proposals in 145 frames.

| Scene and proxy state | Frames with a person proposal / frames |
|---|---:|
| Clear scene, clear | 67/68 |
| Rail, clear | 15/15 |
| Rail, partial cover | 53/54 |
| Post, clear | 20/20 |
| Post, partial cover | 7/7 |
| Post, full cover | 1/42 |
| Torso beyond a side edge, each actor scene | 5/76 |
| Target absent | 0/145 |

At 22.500 s the post masked the entire body grid, but an animated hand and shoe extended past it. The two detector boxes corresponded to those exposed regions. At 11.000 s and 24.500 s, the torso was outside the frame and a leg or foot was still visible. These are limits of the analytic proxy. The detector measures person proposals, including multiple boxes on some frames, and does not assign wearer identity.

## Record

[[projects/drone/rounds/R036-verify-fixed-camera-visibility-controls-against-gazebo|R036]] joined 579 portrait images to 30 Hz geometry with a maximum delta of 14.7 ms. Local capture at `sim/flights/s21_visibility_capture_v2/` records renderer hashes, frame names and logs. The audit uses the saved YOLO11n weights at size 1280 and confidence 0.25. `sim/flights/s21_visibility_score/` holds `frames.csv`, `summary.json`, `transition_review.jpg` and `proxy_boundary_review.jpg`.

## Leads to

Adopt the four scenes as visibility controls. Use the geometry as a coarse label and inspect rendered pixels when a case depends on full occlusion or zero visible print.
