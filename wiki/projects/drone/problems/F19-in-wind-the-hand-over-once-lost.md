---
title: >-
  F19: In wind the hand-over once lost the wearer and climbed away by mistake
category: projects
tags: [drone, problem, follow]
node: problem
id: F19
area: follow
status: done
track: software
found_in: S28
sources:
  - "conversation"
created: 2026-12-16T10:07:48Z
updated: 2026-12-16T16:54:57Z
summary: >-
  In wind the hand-over once lost the wearer and climbed away by mistake
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# F19: In wind the hand-over once lost the wearer and climbed away by mistake

## Problem and evidence

One of the 12 hand-over flights of [[projects/drone/findings/finding-214-the-take-off-only-has-to|finding 214]] (`hand2/hand_06`, 4 m/s wind with 30% gusts). The wearer stood still the whole time.

- 62 to 64 s: the drone rocked from 9 degrees nose-down to 10 nose-up; a gap of 0.7 s between two pictures fell into it, and the wearer was lost for half a second, ten times in the flight altogether.
- 64.4 to 64.9 s: they came back, and the distance read 3.1, 3.0, 2.7, 2.5 m in half a second, all "by the height of the box". Probably the box was still growing at the edge of the picture. That reads as closing at over 1 m/s, so the escape climb went up 1.5 m ([[projects/drone/problems/F17-the-drone-passes-over-a-wearer-who|F17]]).
- From 2.7 m up and turned away the drone did not find them in 6 s and went to Hold: safe, but the follow was over.

## Fix

Proposed, not tried: no closing speed from distances measured in the first half second after the wearer was lost, unless they are nearer than about 1.5 m. And look downward-and-back first after an escape climb, where the wearer was.

## Test and pass mark

`hand_06` and five more in the same wind: the wearer standing still never sets off the climb. The walk-back course of F17 unchanged: 1.0 m or more over the head in every flight.

## History

- Found 2026-12-16 in the hand-over flights. One in twelve, and it ends in a hover, so it does not hold up the decision of finding 214.
- 2026-12-16, 06:40: that flight had 14 gaps of over half a second in its pictures, the simulated camera held up by the PC (`tools/audit/picture_gaps.py`). To be judged again on flights without them before anything is changed.
- 2026-12-16, 11:55: not seen again in the 12 hand-overs of `hand6`, at the real camera's timing and without camera freezes. The false climbs had two causes, both repaired ([[projects/drone/findings/finding-214-the-take-off-only-has-to|finding 214]]): the height's jumps read as speed, and the drone's tipping read as coming nearer.
