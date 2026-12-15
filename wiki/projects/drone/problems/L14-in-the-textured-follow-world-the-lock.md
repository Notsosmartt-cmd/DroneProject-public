---
title: >-
  L14: In the textured follow world the lock took 63 s longer to come
category: projects
tags: [drone, problem, lock]
node: problem
id: L14
area: lock
status: dropped
track: software
sources:
  - "conversation"
created: 2026-12-11T14:46:14Z
updated: 2026-12-11T14:50:54Z
summary: >-
  In the textured follow world the lock took 63 s longer to come
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# L14: In the textured follow world the lock took 63 s longer to come

## Problem and evidence

The one follow run over the textured ground (`gf_follow`, 2026-12-11 09:31, `shirt_follow_mpfb_textured`) waited 74.4 s for the vision lock before Offboard, against about 12 s in the plain follow world in every round. The figures and the course are the same; only the ground's look differs.

## Fix

Read the run's vision log for the first 75 s: whether the detector found the wearer, and what the classifiers answered, against the plain world's first seconds; the textured grass may change the crops' background or the detector's boxes.

## Test and pass mark

Three follow runs in the textured follow world locking within 15 s.

## History

- 2026-12-11: found in ground-flow test 2.
- 2026-12-11 10:25: explained, not a vision fault. The run's vision log against the truth: when the drone was up the wearer was 25-40 m away (in the plain world's first runs about 5-9 m), 20-50 px tall, read "not target" or "can't tell" as at that size anywhere; the lock came at 31.5 s when they turned back towards the drone, was lost at 51 s when they walked out of the picture, and came again at 66.9 s; Offboard waits for the wearer within 10 m (`follow_engage_max_m`, F8). The figures walk from the simulation's start, and the textured world takes longer to load, so the drone takes off later in their walk. Dropped: a course-timing effect of that world, with no change needed in the node.
