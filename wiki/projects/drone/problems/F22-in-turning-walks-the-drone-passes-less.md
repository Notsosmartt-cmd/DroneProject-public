---
title: >-
  F22: In turning walks the drone passes less than a metre over the wearer's head
category: projects
tags: [drone, problem, follow]
node: problem
id: F22
area: follow
status: found
track: software
found_in: R043
sources:
  - "conversation"
created: 2026-12-19T08:56:37Z
updated: 2026-12-19T08:56:37Z
summary: >-
  In about one in eight turning walks the drone passes less than 1 m over the wearer's head as they turn and come towards it; least seen 0.1 m. Never on a straight line. No turning walks on a real flight until it is mended.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# F22: In turning walks the drone passes less than a metre over the wearer's head

## Problem and evidence

When the wearer turns round and walks towards the drone, it climbs over them. Often it does not climb in time:
- **Gazebo:** least room over the head 0.10 and 0.28 m (`walk42` flights 4 and 6), 0.32, 0.32 and 0.43 m (`walk38`), 0.27 m (`walk39`), 0.56 m (`walk40`), 0.65 m (`walk35`). So in five of the seven sets from `walk34` to `walk42`, with the shoulders and without.
- **Fast simulator, `walk41`'s cases:** under 1 m over the head in 17 of 120 flights, under 0.5 m in 9, once near enough to touch. With the rules of first42: 14, 7 and none, so they are not the cause.
- **Straight line, crouches and walls:** none in 240 and 480 fast flights.

## Fix

Not decided. The drone goes at most 2 m/s backwards and begins when the wearer is already close. Candidates: climb as soon as they are seen to turn round; sideways out of their way; a higher follow once they have turned.

## Test and pass mark

On the fast simulator no flight of 120 under 1 m over the head in `walk41`'s cases, the good ones no fewer; then 12 in Gazebo with none under 1 m.

## History

- 2026-12-19: found by comparing close passes in both simulators. Until it is mended a real flight is a straight line.
