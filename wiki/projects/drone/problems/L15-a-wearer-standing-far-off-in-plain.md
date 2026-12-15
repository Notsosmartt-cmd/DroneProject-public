---
title: >-
  L15: A wearer standing far off in plain view is not taken back after a crossing
category: projects
tags: [drone, problem, lock]
node: problem
id: L15
area: lock
status: in-progress
track: software
found_in: R030
sources:
  - "conversation"
created: 2026-12-13T01:43:49Z
updated: 2026-12-13T01:48:46Z
summary: >-
  A wearer standing far off in plain view is not taken back after a crossing
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# L15: A wearer standing far off in plain view is not taken back after a crossing

## Problem and evidence

Round `look_others` (2026-12-12 20:32, the hover course with the print look-alike, first flight): at 43 s the look-alike crossed in front of the wearer, who stood far off (a box 250 px high, later 212 of 960). The tracker gave the wearer a new number. For six seconds they stood still in plain view, almost where they were lost (634 to 659 px across, 255 to 248 px high), with nobody else there but the look-alike, already rejected at -8 to -20. Their new number stayed at -0.06: the shirt checks answered "can't tell" at that size, so the lock was never taken back and the hover ended.

## Fix

Not chosen. One way: when the locked number has just been lost at a crossing and a new one appears at the same place and size within about a second, with everybody else in view rejected, join the two. It must not join the look-alike: [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]].

## Test and pass mark

The hover course with the red top and with the print look-alike, 10 flights each: no flight lost with the wearer in plain view, and no more time on the wrong person than before.

## History

- 2026-12-12: found while checking the search turn of [[projects/drone/problems/F17-the-drone-passes-over-a-wearer-who|F17]]; not started.
- 2026-12-12 21:15: built (`node/src/vision/rejoin.hpp`, `lock_rejoin_s` 3): the lock passes to a new number when it appeared after the wearer was lost, nearly at their place and at their size, and everybody who was about at that moment is still in view and ruled out (evidence at or below -3), so nobody who crossed can be the new one. 7 cases in the unit tests. Replayed over the vision logs of 542 flights of 2026-12-11 and 12: it fires once, in the flight this problem was found in, about a second after the loss, and on the wearer; never on anyone else. Adopted in both config files. Being flown: round `rejoin`, the two hover courses.
