---
title: >-
  S44: The fast simulator knows the shirt check only from the old clips, not from the six real follows
category: projects
tags: [drone, problem, simulator]
node: problem
id: S44
area: simulator
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-22T00:12:05Z
updated: 2026-12-22T00:12:05Z
summary: >-
  The fast simulator knows the shirt check only from the old clips, not from the six real follows
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-22
---

# S44: The fast simulator knows the shirt check only from the old clips, not from the six real follows

## Problem and evidence

The fast simulator takes the shirt check's errors on real footage from the clips of 2026-12-03 (`FAST_REAL`, findings 266 and 268). The six real follows now record every person's shirt score per picture, with the person's size: the wearer under 0.5 in 49% at 150-250 px, 27% at 250-400 px and 9% over 400 px ({ME}).

## Fix

To be weighed: Add the six follows' shirt-answer stretches to the library (test only, no pictures leave the private folders).

## Test and pass mark

The fast simulator replays flights 44 and 45 with held and losses a minute within a few points of the real ones.

## History

- 2026-12-21: found while compiling the real follows ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]).
