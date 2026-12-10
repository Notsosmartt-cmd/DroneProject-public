---
title: >-
  H9: The autopilot's height settings are not set from a hover log
category: projects
tags: [drone, problem, bench]
node: problem
id: H9
area: bench
status: open
lane: bench or field
track: hardware
blocked_by: "H2"
sources:
  - "local: wiki/references/drone-close-follow-height-and-distance-research.md"
created: 2026-12-10T04:41:11Z
updated: 2026-12-10T04:41:12Z
summary: >-
  PX4's height reference and ground-effect value should be set from the real drone's first hover log; there is no hover yet.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# H9: The autopilot's height settings are not set from a hover log

**Status:** open · **Who:** hardware (needs the owner's hands); waits for H2 · **Waits for:** H2

## Problem and evidence

PX4's long-term height reference (`EKF2_HGT_REF`) and its ground-effect value (`EKF2_GND_EFF_DZ`) are at their defaults. They are meant to be set from the dip the barometer shows in a take-off or landing log ([[references/drone-close-follow-height-and-distance-research|the close-follow research page]]).

## Fix

After the first tethered hover (H2): an agent reads the log, sets the two values and records them in the build tracker. The owner flies the hover.

## Test and pass mark

A second hover log at 2 m: the height the autopilot reports stays within 0.3 m of a tape for one minute.

## History

- Split out of F4 when the work order was divided into software and hardware: F4 keeps the software part (height from the picture).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · [[projects/drone/plan/work-order-hardware|the hardware work order]]
- The software part: [[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]
