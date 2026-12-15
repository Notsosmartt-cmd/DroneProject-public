---
title: >-
  Finding 178: A foreground look-alike can remove the target detector match
category: projects
tags: [drone, finding, audit]
node: finding
id: 178
number: 178
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:49:52Z
updated: 2026-12-13T04:49:52Z
summary: >-
  A foreground look-alike can remove the target detector match
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 178: A foreground look-alike can remove the target detector match

## What was found

In a fixed-camera crossing, the alternate-print actor obstructed the wearer at 22.000 and 22.252 s. It filled 29.8% and 45.9% of the rectangular wearer-only reference box. At peak cover, the visible target retained 8,233 of 17,025 reference pixels. The two actor masks were distinct and the wearer mask stayed inside its clear counterpart for every frame.

The same two frames had 11.6% and 19.0% foreground pixels within the detected target box, below the 20% crop rule. With the v3 Blender preparation settings and greedy visible-box matching at IoU 0.5, the detector matched the target on 17/17 clear frames and 16/17 crossing frames. It matched the alternate-print actor on 17/17 crossing frames. The missed match was at 24.500 s, where only a foot-sized 375 pixels of target remained at the image edge. Both masks show zero overlap within the reference target box at that time. These crop counts do not measure tracking or shirt identity decisions.

## Record

[[projects/drone/rounds/R039-measure-alternate-print-foreground-cover-with-separate|R039]] captured 17 timestamp-paired images with the existing alternate-print mesh and compared them with the verified clear capture. `sim/flights/s24_foreground/` contains `overlap.csv`, `detector_crop_overlap.csv`, `foreground_mask_review.jpg` and the local scoring script. YOLO11n used 1280 inputs and confidence 0.25.

## Leads to

Keep this as a regression clip for different meanings of overlap, missing detections and identity. Production crop filters use the measured detection box. A future Blender pilot should report unmatched targets as well as crops rejected for overlap.
