---
title: >-
  Finding 221: With a wearer who walks the hand-over holds when the camera keeps their feet in view
category: projects
tags: [drone, finding, audit]
node: finding
id: 221
number: 221
status: recorded
sources:
  - "conversation"
created: 2026-12-16T23:09:38Z
updated: 2026-12-16T23:09:38Z
summary: >-
  With a wearer who walks the hand-over holds when the camera keeps their feet in view
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 221: With a wearer who walks the hand-over holds when the camera keeps their feet in view

## What was found

The running record, newest last. Twelve paths (`tools/one_button/cases/walk1.json`), three of them and three standing hand-overs on the real Pi; the marks are in that file.

| Set | What was new | Walking, of 12 | On the real Pi, of 6 | Gave up |
|---|---|---|---|---|
| `walk1`, `pi1` | as the standing hand-over was adopted | 4 | 4 | 7 |
| `walk2`, `pi2` | the search after a loss | 4 | (1 of 3, walking only) | 2 |
| `walk4`, `pi4` | the faster height, known again by place | 5 | 4 | 0 |
| `walk5`, `pi5` | the turn stops for somebody who may be them | 5 | 3 | 0 |
| `walk6`, `pi6` | the camera 10 degrees further down | 7 | 5 | 0 |
| `walk7`, `pi7` | the same, and the drone's own speed taken out of the climb (disturbed by the PC) | 6 | 4 | 0 |
| `walk8` | the camera as mounted, the distance carried on without the feet | 5 | not flown | 0 |

**14:05, the walking wearer: 4 of 12, not met** (`walk1`, build first7). The first tries (`sparse_paths`) are void: the paths had too few points and the simulated figure lunged at corners at up to 5 m/s. With points every 0.2 s the figure's place and the Pi's measured distance agree to 0.1 to 0.4 m.

| What | Flights |
|---|---|
| Good: the circles, the square, the wandering | walk_01, 02, 07, 10 |
| Climbed out of the way, lost the wearer, gave up after 6 s | walk_03, 05, 06, 08, 09, 11, 12 |
| Went up every 12 s from a brisk walker to and fro, found them again each time, 24% in range | walk_04 |

No flight could have touched the wearer and none ended with the other person.

**On the real Pi** (`pi1`, bench.conf and the package's settings, the PC playing the AI Camera): 3 of 3 with the wearer standing (1.92 to 2.01 m high, 2.53 to 2.61 m away, 13.6 to 14.8 pictures a second, 45 C at most, never throttled); 1 of 3 walking, the same fault.

Two causes, both in the node:

1. **After a climb it could not find its way back.** At 3.5 m up the camera sees nobody who is close by. It turned round once at 45 degrees a second and gave up after 6 s, before the circle was whole. New: `find_again_s` (30): the turn is finished, then a slow look right round, and a gentle approach as after the take-off; `escape_unseen_s` (3): unseen that long it comes down to 0.6 m over the held height, 0.9 m over a head. The climbs themselves are mostly right: of 93 in 80 recorded flights 66 came with the wearer passing within 0.8 m; no rule tried (width share 0.25 to 0.5, shorter looks back, width alone) does better.
2. **The height from the picture was too slow for the drifting barometer.** In walk_03 the drone was at 2.40 m and believed 1.92: the wearer at 2.65 m read as 1.5 m, and it climbed. The picture had it right. Averaged over 1 s in place of 3 (`visual_height_tau_s`) the error over 95% of the time falls from 0.29 to 0.16 m (hand6) and from 0.34 to 0.24 m (walk1), worked out again from the recordings. Shorter is better still here, but real boxes will be noisier than the simulator's.

Flying: `walk2` and `pi2` with the search, `walk3` and `pi3` with the faster height too.

**14:55, `walk2` and `pi2`, with the search: 4 of 12 and 1 of 3.** It gave up in 2 flights instead of 7, but took 10 to 25 s to find them. After the wearer has walked under it the drone sees their back; the shirt check answers "can't tell", and the search turned on past them.

**15:58, `walk4` and `pi4`, with the faster height and the wearer known again by place (`find_by_place_s` 20: the only one in view it could be, near enough to have walked there): 5 of 12, and 4 of 6 on the real Pi.** No flight gave up, none ended with the other person, no touch. The circles, the square, the wandering and the figure of eight pass; 01, 02 and the Pi's 01 without one climb. The seven others are the paths on which the wearer keeps turning round and walks straight at the drone every 12 to 25 s: 22 to 58% in range, 6 to 18 s at the longest to get back. On the walk-back course the ordinary follow has 32 to 38%, so 70% may be out of reach there; the mark stays as written, and the time to get back is what is worked on (`walk5`, `pi5`: the turn stops as soon as somebody who may be the wearer comes into view).

**16:58, `walk5` and `pi5`, the turn stops for somebody who may be the wearer: 5 of 12 and 3 of 6** (the Pi's circle at 69.8% in range, mark 70). All 18 followed to the end, no touch, never the other person. Losses that lasted over 8 s: 5 of 31 against 7 of 31 in `walk4`; too few to call it better.

**18:03, `walk6` and `pi6`, the camera 10 degrees further down: 7 of 12 and 5 of 6** ([[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]). Left: the paths on which the wearer turns round and comes back (03, 04, 06, 08, 09).

**What sets off the climbs that are left** (29 of them, with the true distances): in about half the wearer stands still, 2.1 to 2.4 m away, at the moment of turning round, and it is the drone that still comes on at about 1 m/s. Its own speed was counted as theirs. It was braking already and would have stopped in time; instead it went up, lost them, and then they did walk under it. Now the drone's own speed is taken out: only the wearer's own coming is carried ahead, and the drone's counts with the way it needs to stop (`escape_own_brake_m_s2` 3; build first11, 983 checks). Flying: `walk7`, `pi7`, then the walk-back and the ordinary course again.

**19:15, `walk7` and `pi7`, the drone's own speed taken out of the climb: 6 of 12 and 4 of 6, no better** (losses 27 against 20). And less safe: in two of the six walk-backs of `cross_first11` the drone passed 0.36 and 0.73 m over the head, against 1.37 m or more in `cross_first6`. **Not adopted**; the rule stays in the code, off (`escape_own_brake_m_s2` 0). The false climbs come from a wrong distance, not from the rule: [[projects/drone/findings/finding-222-the-camera-looks-too-high-for|finding 222]].

**19:50, part of `walk7` and `pi7` does not count.** Windows was defragmenting G:, a hard disk, from 18:19 to 19:00, 19:15 to 19:19 and again from 19:30 (its own maintenance, when nobody uses the PC). The take-off tests wrote their logs there, the simulator waited for its own log lines, and PX4 lost its barometer: 8 of the 12 flights of `walk7` (04, 05, 06, 08 to 12), 3 of `pi7`, and the first three of `walk8`, with no pictures for 3 to 4 s in three of them. None in `walk5` and `walk6`. So `walk7` says little about the rule or the tilt; the two low passes of `cross_first11`, whose logs are on Linux's own disk, stand. `takeoff_case.py` now flies with its logs on Linux's disk and copies them afterwards.

**20:37, `walk8`, the camera as mounted and the distance carried on without the feet: 5 of 12, as `walk5`.** Not disturbed by the PC, all followed to the end, no touch, never the other person. Losses 33 (31), found again within 6.4 s in 90% (10.5), over 8 s 3 (5). The distance is right now and it changed little: see the numbers below.

| At the moment of a climb | `walk5` | `walk8` |
|---|---|---|
| Climbs | 32 | 38 |
| Distance read wrong by (middle) | 0.36 m | 0.11 m |
| Read over 0.4 m short | 11 | 0 |
| Wearer slower than 0.5 m/s (stopped or turning round) | 21 | 26 |
| Distance lost in the second before (middle) | 0.77 m | 0.81 m |
| Wearer then within 0.8 m within 3 s | 17 | 21 |
| Never nearer than 1.8 m: the climb was not needed | 11 | 10 |

So the false distance was real but not the main cause. The wearer stops to turn round, the drone still flies at 1.0 to 1.5 m/s, and the gap shrinks by 0.8 m in a second. The rule sees that as somebody coming at it. Then, in about half, they do walk back at it. The next thing to fix is the drone's own approach: [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]].

`pi8` is not flown: the owner needs the Pi's network port (2026-12-16).

**21:19, `cross_first12` and `norm_first12`.** The ordinary course as before (76 to 78% in range, nearest 1.71 m). The walk-back course **not met**: 1.38, 0.43, 0.23, 0.70, 0.54 and 1.45 m over the head, against 1.37 m or more in `cross_first6`. The rule about the drone's own speed is off here, so the low passes of `cross_first11` were not its doing alone, as written above. Traced second by second: the old distance read short, and the drone went up early because of it; with the distance right it goes up 0.2 to 0.4 s before they are under it, too late. (In these courses the drone's body flies at 1.75 m, the older camera's height; on the drone as built it is 2.0 m.) `range_carry` is not adopted without a better approach: [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]].

**2026-12-17, 00:10: the owner's decision: judge the walking flights on recovery.** Not on 70% of the time in range (still reported): back within 5 s after too near and within 10 s after too far, never able to touch, at least 1.0 m over the head whenever they pass under, still following at the end, the height right, never the other person. 11 of 12 to pass. Scored again by it (`tools/one_button/takeoff_case.py --score`, sets up to `walk10` with `OLD_BENDS=1`, the walker they were flown with):

| Set | Good of 12 | What failed |
|---|---|---|
| `walk5` | 5 | too far for 11 to 23 s (5), under 1 m over the head |
| `walk8` (distance without the feet) | 6 | under 1 m over the head (5), too far |
| `walk13` (five flown) | 4 of 5 | too near 5.7 s and 0.47 m over the head |
| `walk14` (approach of F20) | **9** | 06: 0.24 m over the head, 5.3 s too near; 09: too far 18.3 s; 12: too far 10.6 s |

## Record

`sim/flights/takeoff/walk1` to `walk7`, `pi1` to `pi7`; cases of the same names.

## Leads to

[[projects/drone/findings/finding-219-the-tries-of-the-hand-over|finding 219]], [[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]
