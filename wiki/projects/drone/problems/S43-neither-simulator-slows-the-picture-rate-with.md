---
title: >-
  S43: Neither simulator slows the picture rate with more people in view as the Pi does
category: projects
tags: [drone, problem, simulator]
node: problem
id: S43
area: simulator
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-22T00:12:05Z
updated: 2026-12-22T00:12:05Z
summary: >-
  Neither simulator slows the picture rate with more people in view as the Pi does
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-22
---

# S43: Neither simulator slows the picture rate with more people in view as the Pi does

## Problem and evidence

On the Pi the shirt check takes about 40 ms a person, so the picture rate falls from 14.1 to 10.3-11.9 a second with two people and 10.4-10.8 with three ({ME}, {L22}). Gazebo runs the checks on the PC, and the fast simulator does not model the Pi's speed (`tools/fast_sim/README.md`), so neither sees that drop.

## Fix

To be weighed: Let the picture interval in both grow with the number of people, by the measured figures.

## Test and pass mark

A two-person Gazebo set shows 10-12 pictures a second, as on the Pi.

## History

- 2026-12-21: found while compiling the real follows ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]).
