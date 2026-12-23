---
title: >-
  L22: The shirt check costs about 40 ms a person, so with two or three people in view the picture rate falls from 14 to about 10.5 a second
category: projects
tags: [drone, problem, lock]
node: problem
id: L22
area: lock
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-21T23:46:38Z
updated: 2026-12-21T23:46:38Z
summary: >-
  The shirt check costs about 40 ms a person, so with two or three people in view the picture rate falls from 14 to about 10.5 a second
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# L22: The shirt check costs about 40 ms a person, so with two or three people in view the picture rate falls from 14 to about 10.5 a second

## Problem and evidence

On the drone, the shirt check costs about 40 ms for each person in view: identity 42, 82 and 89 ms with 1, 2 and 3 people. The picture rate falls from 14.1 to 11.2 and 10.8 a second, and the CPU sits at 87-89% ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]; flights 44, 45, `run_*_vision.csv`, `_system.csv`).

## Fix

To be weighed: check only the people who could be the wearer (near where the wearer was), or check others less often.

## Test and pass mark

On the Pi with a recorded set of two- and three-person pictures: 13.5 a second or more, with the same identity results.

## History

- 2026-12-21: found in flights 44 and 45 ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
