---
title: >-
  Finding 172: Saved render and Gazebo camera boxes differ in where they reach the frame edge
category: projects
tags: [drone, finding, audit]
node: finding
id: 172
number: 172
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:25:05Z
updated: 2026-12-13T04:25:05Z
summary: >-
  A centered portrait reframe adds side cuts to existing renders. The matched simulator courses produce more vertical edge events than side edge events.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 172: Saved render and Gazebo camera boxes differ in where they reach the frame edge

## What was found

Counted target boxes within 3 px of a frame edge on saved Blender still metadata. A centered raster swap models the horizontal change at the same pixel focal length and aim. The original boxes are clipped to the landscape raster, so the calculation cannot recover off-frame vertical portions or describe the actual visible shirt pixels.

| Training frame source | Target boxes | Landscape side edge | Landscape vertical edge | Portrait side edge or outside | Newly at portrait side or outside |
|---|---:|---:|---:|---:|---:|
| v3.2 a | 808 | 4 | 0 | 38 | 34 |
| v3.5 pilot1 | 333 | 25 | 18 | 60 | 35 |
| v3.5 pilot1 under 4 m | 78 | 10 | 13 | 26 | 16 |

Across all five matched R034/R035 seeds, the normal landscape course had 0 side and 896 vertical edge events among 7,948 bridge-visible target frames. The normal portrait course had 0 and 588 out of 7,985. Crossing landscape had 0 and 691 out of 5,536. Crossing portrait had 32 and 589 out of 6,380. These counts use camera truth boxes from correlated sequences, with different durations and with missing or outside projections excluded from the visible denominator.

## Record

`tools/audit/portrait_framing.py` read frozen v3.2 a and v3.5 pilot1 and val1 metadata. It recomputed the denominators of the scored simulator captures from their active windows. The full comparison is in `sources/downloads/real_coverage_r031/portrait_framing_seeds11_15.json`, using `--seeds 11 12 13 14 15`. The first three seeds remain in `portrait_framing_seeds11_13.json` in the same directory. `test_portrait_framing.py` checks new side cuts, boxes completely outside the horizontal crop and the censored vertical extent.

## Leads to

[[projects/drone/problems/C24-the-stills-are-landscape-the-mounted-cameras|C24]]. Retain deliberate tests for both side and vertical edges. Pilot sampling should distinguish changed lens and aspect ratio, changed aim offsets, and true obstruction. A central portrait crop of the old landscape stills would omit the additional floor and sky, so use it to audit side coverage only.
