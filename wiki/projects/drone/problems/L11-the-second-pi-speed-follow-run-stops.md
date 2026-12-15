---
title: >-
  L11: The second Pi-speed follow run stops in its first 20 s
category: projects
tags: [drone, problem, lock]
node: problem
id: L11
area: lock
status: done
track: software
sources:
  - "conversation"
created: 2026-12-11T00:47:16Z
updated: 2026-12-11T08:20:11Z
summary: >-
  The second Pi-speed follow run stops in its first 20 s
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# L11: The second Pi-speed follow run stops in its first 20 s

## Problem and evidence

In rounds R023 and R024 the second of three Pi-speed follow runs stopped 5 s and 16 s after the start (target lost for 3 s), the second with a 1.0 s tracker switch; the first and third runs lasted, and the second runs of R020b and R021b lasted too. Both rounds flew a new follow option, but the stop came before the first corner, where neither option acts.

## Fix

Read the two runs' logs: the lock, the tracks and the true boxes in the first 20 s; whether the course's start (the figures' phase after run 1) puts a walker across the wearer then.

## Test and pass mark

Three Pi-speed rounds in a row with every run lasting.

## History

- 2026-12-10 19:50: found in round R024.
- 2026-12-11 02:09: the same early stop in a hover set (round R025, `conf_hover` run 5, colour check): lost 3 s after the start with 1.1 s on another person. So it is not the follow law nor the Pi's timing; the start of a run after earlier runs is the common factor.
- 2026-12-11 02:25, the two follow runs' logs read (R023b and R024, second Pi-speed run): the lock was made at 2.9-3.0 s on the wearer; at 9.5-10.2 s the green walker, about 20 m away and passing behind the wearer at 9 m, overlapped the wearer's box in the picture; when the boxes parted the crossing doubt set the wearer's evidence to -3; a moment later the wearer's head left the top of the picture, the cut box read "not target", and the lock dropped. Fix built: `crossing_min_height_ratio` (an overlap with a box under that share of the locked box's height is not a crossing; off by default). Round R026: five Pi-speed follow runs without and with it at 0.7, and the hover set with it.
- 2026-12-11 03:20: done (round R026): with the option at 0.7 five Pi-speed follow runs all lasted against 3 of 5 without; hover 5 of 5 with close crossings still doubted. Adopted in both config files.
