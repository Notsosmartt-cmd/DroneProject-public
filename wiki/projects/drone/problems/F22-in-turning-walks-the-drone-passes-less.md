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

**How it comes about** (five passes traced): the wearer is 3.5 to 5 m ahead and the drone is catching up at about 2 m/s when they turn round. They meet about 1.3 s after the turn began. The shrinking distance tells the drone of it half a second before.

## Fix

Not mended. Tried first, `turned_round.hpp` (first43, off by default): the shoulders tell of the turn. From behind the left one is on the left, side-on they nearly coincide, from the front they have changed sides. In recorded Gazebo walks two looks told of **all 106 turns towards the drone, half of them within 0.26 s** of their beginning. The rule also fires at corners (76 times) and for nothing (23 times). `walk41`'s cases, 120 fast flights each, new torso classifier:

| Once they have turned | Good | Under 1 m over the head | Under 0.5 m | Far over 10 s |
|---|---|---|---|---|
| as before | 60% | 11 | 7 | 31 |
| back at 1 m/s | 59% | 11 | 7 | 29 |
| back at 2 m/s | 60% | 12 | 9 | 28 |
| the same, and 1 m/s at most when side-on | 61% | 10 | 8 | 30 |
| back at 2 m/s and up, within 4 m | 43% | 11 | **1** | 38 |

Told early, the drone still comes on at 2 m/s and needs its time to stop.

**Second, more room for catching up than for keeping pace** (`follow_catch_floor_m`, first45, off by default), and then all settings together, on walks of their own: [[projects/drone/findings/finding-258-on-walks-never-seen-todays-version|finding 258]]. The shares of good flights in the table above are too low (the fault in finding 258); the passes are right.

**Third, stepping aside** (`turned_aside_m_s`, first46, off by default): their front seen just after the turn, the drone goes to the side for 1.6 s, still turned to them. `walkg3`, 40 random walks, 320 fast flights each:

| | Good | Under 1 m over the head | Nearer than 1 m | Could touch |
|---|---|---|---|---|
| as it is | 52% | 43 | 90 | 3 |
| aside at 2 m/s | 51% | **29** | **50** | 2 |
| 0.9 m up for 1.5 s | 34% | 66 | 136 | **9** |
| both | 38% | 35 | 64 | 4 |

- **A climb that ends by itself is dangerous:** the drone comes down while they are still under it. Not to be used (`turned_up_m`, first47, stays off).
- Of 38 passes left with stepping aside, 25 are still the turn itself: it is known when they are 2.5 m away and a second from the drone, which by then is half a metre aside. 12 happen while the drone has not found them yet or has lost them.
- Stepping aside is blind: the camera does not look that way. Only where there is room.

## Test and pass mark

On the fast simulator no flight of 120 under 1 m over the head in `walk41`'s cases, the good ones no fewer; then 12 in Gazebo with none under 1 m.

## History

- 2026-12-19: found by comparing close passes in both simulators. Until it is mended a real flight is a straight line.
- 2026-12-19, 07:13: 174 combinations of settings searched; none mends it.
- 2026-12-19, 08:16: searched with stepping aside and the mended count: a third fewer close passes, half the near approaches, no more good flights ([[projects/drone/findings/finding-259-stepping-aside-halves-the-near-approaches|finding 259]]). Left to try: to know of the turn while they are still further off, by not following so near a brisk walker; to keep out from over them while searching (12 of 38 passes).
- 2026-12-19, 10:38: the commonest failure is not the pass but what follows: lost straight ahead, the drone turned away and looked right round. Mended in the fast simulator, with a small gain on unseen walks; prior work read ([[projects/drone/findings/finding-264-lost-straight-ahead-the-drone-turned|finding 264]]).
- 2026-12-19, 14:07: four causes found and mended on the branch `walks-turns`, off by default ([[projects/drone/findings/finding-270-in-turning-walks-the-drone-judged|finding 270]]). Fast simulator, unseen walks: 58 to 72% good, passes under 1 m 12 to 6%. Gazebo does not confirm it yet (15 to 12 good of 23); 24 new pairs are flying. Not on the drone.
- 2026-12-19, 14:52: the line above on Gazebo is void in most part: the sets lacked the package's search settings (finding 270). The only pairs with the right ones: 8 and 8 good of 11. Flown again as `walk53` and `walk54`, made by `as_released.py`.
- 2026-12-19, 15:30: with the right settings no gain in Gazebo: 18 and 18 good of 24 unseen walks, 26 and 25 of 35 in all. Not adopted. What costs the time is turning the wrong way while they are out of view ([[projects/drone/findings/finding-271-out-of-view-the-drone-turned|finding 271]]); one change for that is flying as `walk55`.
- 2026-12-19, 16:06: `walk55`: no gain either, 16 good of 24 for 18. Not adopted. The released settings stand.
- 2026-12-19, 16:26: `walk56`, only the truer distance: 18 good of 24 for 18; nothing adopted today. **Where to go on:** 18 of 19 long losses follow a pass within 1 m (finding 271), so the pass has to be prevented: keep to one side of their way. Judge it in Gazebo by the nearest distance and the number of passes, which show a difference in fewer flights than good or not good; the fast simulator is too kind about losses (finding 270).
- 2026-12-19, 16:32: **a little to one side of their way** (`beside.hpp`, `beside_m`, branch `walks-turns`, off by default), fast simulator, 640 walks each: passes under 1 m over the head 10.6 to 3.0%, nearer than 1 m 25 to 9%, good 61 to 78% (1.6 m, up to 1.5 m/s, with the truer distance of finding 270). The strongest effect on passes of anything tried. **Not to be used yet:** crouches and walls fall from 100 to 65 to 87%, since shoulders seen from an angle read too far ([[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]]). F24 comes first, then this again, then Gazebo.
