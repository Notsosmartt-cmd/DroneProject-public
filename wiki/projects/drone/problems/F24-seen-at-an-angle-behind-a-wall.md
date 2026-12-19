---
title: >-
  F24: Seen at an angle behind a wall the shoulders read too far and the drone comes onto the wearer
category: projects
tags: [drone, problem, follow]
node: problem
id: F24
area: follow
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-19T21:32:46Z
updated: 2026-12-19T21:32:46Z
summary: >-
  With the legs hidden the distance comes from how wide the shoulders are. Seen from an angle they are narrower and read too far: 3.2 m for 2.4, in the fast simulator down to 0.04 m from the wearer. All wall tests so far had the drone straight behind.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# F24: Seen at an angle behind a wall the shoulders read too far and the drone comes onto the wearer

## Problem and evidence

Found on 2026-12-19 while the drone was made to follow a little to one side ([[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]]). Fast simulator, `low18` and `low22`, 96 flights: nearer than 1 m in 19, with the released settings in none. Traced (`low18` flight 6): the wearer stops behind a wall, the drone looks at them 25 to 55 degrees off their back. Their shoulders are then that much narrower in the picture: judged 3.2 m, true 2.4; judged 2.7, true 1.7. The nearer it comes, the larger the angle and the error.

The side step brings the angle about, but nothing says that it needs one: every wall set has the wearer walk straight at the wall with the drone behind them. Somebody who turns behind a wall, or walks up to it at a slant, shows the same view. Not tried yet with the released settings.

## Fix

Their way is known while they walk (`walk_on.hpp`), so the angle is too: the shoulders' width divided by its cosine, the last angle kept once they stand. Over some 45 degrees the shoulders are not to be believed at all; then the last place they were trusted at.

## Test and pass mark

- First the released settings on walls reached at a slant and with a turn behind the wall, in the fast simulator and then 8 in Gazebo.
- Mark: never nearer than 1 m, 8 of 8.

## History

- 2026-12-19: found; no change made. The first real flights are in open ground without walls.
