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

## Record

`sim/flights/takeoff/walk1` to `walk7`, `pi1` to `pi7`; cases of the same names.

## Leads to

[[projects/drone/findings/finding-219-the-tries-of-the-hand-over|finding 219]], [[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]]
