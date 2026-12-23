---
title: >-
  L23: Facing into a low sun the wearer is a dark outline and the shirt check turns them down
category: projects
tags: [drone, problem, lock]
node: problem
id: L23
area: lock
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-21T23:46:38Z
updated: 2026-12-21T23:46:38Z
summary: >-
  Facing into a low sun the wearer is a dark outline and the shirt check turns them down
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# L23: Facing into a low sun the wearer is a dark outline and the shirt check turns them down

## Problem and evidence

In flight 45, at 29 s Pi time, the wearer stood with the low sun behind them, inside the picture. The video shows two dark outlines. The shirt check scored the wearer 0.0, and the drone lost them for 12.8 s and turned 345 degrees to find them again ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]). The training sets may hold few backlit pictures.

## Fix

To be weighed: count backlit wearers in the data pools first (a data candidate, C page, if short). In the program, hold a wearer whose score drops while their place and size stay steady.

## Test and pass mark

The flight-45 backlit stretch replayed: the wearer kept. No lock onto another person in the other flights' replays.

## History

- 2026-12-21: found in flight 45 ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
- 2026-12-21: the data side is candidate [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]].
