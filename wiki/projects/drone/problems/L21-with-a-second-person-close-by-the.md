---
title: >-
  L21: With a second person close by the drone drops the wearer for a moment about ten times a minute
category: projects
tags: [drone, problem, lock]
node: problem
id: L21
area: lock
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-21T23:46:37Z
updated: 2026-12-21T23:46:37Z
summary: >-
  With a second person close by the drone drops the wearer for a moment about ten times a minute
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# L21: With a second person close by the drone drops the wearer for a moment about ten times a minute

## Problem and evidence

In flights 44 and 45 ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]) a second person was in view in 34% and 28% of pictures, against 1% in flight 40. The drone never locked onto them. It did drop the wearer: 10 and 8 losses where it saw someone and did not take them for the wearer, and others where the wearer's sighting was too brief. That made 12.3 and 8.0 losses a minute, against 3.2 in flight 40. The wearer's shirt score falls under 0.5 in 16-35% of their pictures in every flight, including flight 40. Another person scored over 0.5 in 14% of theirs. Some of those may be the wearer under a new track number; the records cannot tell. `identity_all.py`, `losses_44_45.py`.

## Fix

To be weighed: keep a lost wearer's place and speed and take back the nearest person there sooner, and replay the two flights' tracks through the identity logic before flying anything.

## Test and pass mark

Replays of flights 44 and 45 (and 41, 43 with other people): fewer losses a minute with no lock onto another person; then a Gazebo set with two people.

## History

- 2026-12-21: found in flights 44 and 45 ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
