---
title: >-
  L20: Real back views of the wearer are refused one time in four and the follow lets go
category: projects
tags: [drone, problem, lock]
node: problem
id: L20
area: lock
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-19T16:00:26Z
updated: 2026-12-19T16:00:26Z
summary: >-
  On real photos the two classifiers call the wearer's back not target 24 times in 100, in Gazebo almost never. With the real shares the straight follow falls from 93 to 74% good in the fast simulator and lets go for good in 7%.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# L20: Real back views of the wearer are refused one time in four and the follow lets go

## Problem and evidence

The follow sees the wearer's back nearly all the time. On the real crops of 200 px and more the pair the drone flies with calls it target 47%, can't tell 30%, not target 24% ([[projects/drone/findings/finding-262-the-real-crops-by-view-and|finding 262]]); Gazebo's figure is confirmed 99%. With the real shares in the fast simulator ([[projects/drone/findings/finding-266-with-the-shirt-answered-as-on|finding 266]]) the straight line falls from 93 to 74% good, with the back to the drone at the start from 96 to 62%. Doubt costs nothing; refusals do.

## Fix

Two ways, side by side:

1. **The follow.** For the one it already follows, an answer against them counts for less while the shoulders say that it sees a back, as half hidden behind a wall ([[projects/drone/problems/L19-half-hidden-behind-a-wall-the-wearer|L19]]). The new search ([[projects/drone/findings/finding-264-lost-straight-ahead-the-drone-turned|finding 264]]) already wins back half of the loss on the straight line.
2. **The classifier.** One that refuses fewer backs at the same strictness with strangers. A matter of data: the owner's yes.

## Test and pass mark

- Fast simulator with `FAST_REAL=0.44`, sets never used for choosing: straight line and back to the drone at 90% good or more, let go for good 1% at most.
- As in Gazebo (without it) nothing lost, and the walls at 8 of 8 in Gazebo.
- On the real clips no more seconds on strangers than today. The real photos only test; no threshold is chosen on them.

## History

- 2026-12-19: found while the follow was flown with the real shares (round R044's count).
- 2026-12-19, 11:42: built and judged ([[projects/drone/findings/finding-268-refusals-counted-a-third-while-nobody|finding 268]]): a refusal of the one followed counts a third while nobody else is in view (`identity_alone_against`, first51). Straight line 99%, back 94%, let go 1 and 5%; real clips 35 s on strangers as before. The mark's 1% is met on the line, not with the back to the drone at the start. In the package for today's flight.
- 2026-12-19, 12:15: flown in Gazebo as released: `first2` 12 of 12, `low33` 8 of 8, `first_pi` 3 of 3 with the real Pi.
- 2026-12-20: on the first real follow 25% of the answers on the wearer were "not the shirt", mostly from behind; the lock held through them ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]).
