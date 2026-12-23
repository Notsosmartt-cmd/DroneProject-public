---
title: >-
  S41: The simulated walks never go faster than 1.4 m/s, the real wearer walks up to about 2 m/s
category: projects
tags: [drone, problem, simulator]
node: problem
id: S41
area: simulator
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-22T00:12:02Z
updated: 2026-12-22T00:12:02Z
summary: >-
  The simulated walks never go faster than 1.4 m/s, the real wearer walks up to about 2 m/s
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-22
---

# S41: The simulated walks never go faster than 1.4 m/s, the real wearer walks up to about 2 m/s

## Problem and evidence

The case files' walker goes 1.0 m/s in the middle and 1.4 m/s at most (2,217 cases in `tools/one_button/cases/`). In the six real follows the drone's ground speed reached 1.8-2.2 m/s in the top tenth, and the program put the wearer at 1.9-2.4 m/s there ({ME}). The trailing of {F23} comes from those stretches, so the simulators judge the follow on easier walks than the real ones.

## Fix

To be weighed: Add cases with stretches at 1.6-2.2 m/s, from the real flights' speed spread (`real_follow_figures.json`).

## Test and pass mark

The new walks reproduce the real trailing at 4 m (true distance middle 5.3-6.5 m) before any follow change is judged on them.

## History

- 2026-12-21: found while compiling the real follows ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]).
