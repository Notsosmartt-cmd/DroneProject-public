---
title: >-
  Finding 254: A wall that hides the legs all at once makes the wearer a new person to the tracker
category: projects
tags: [drone, finding, audit]
node: finding
id: 254
number: 254
status: recorded
sources:
  - "conversation"
created: 2026-12-19T07:49:05Z
updated: 2026-12-19T07:49:05Z
summary: >-
  first40: straight line 12 of 12, both repeated crouch and wall sets 8 of 8, a new wall set 6 of 8, turning walks 9 of 12. Both wall misses: the box lost two thirds of its height in one picture and got a new number.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 254: A wall that hides the legs all at once makes the wearer a new person to the tracker

## What was found

`shirt_node_first40`, 48 flights, 2026-12-19, 01:47 to 02:48, none disturbed:

| Set | What | Result | Mark |
|---|---|---|---|
| `line17` | straight line | 12 of 12 | 11, met |
| `low18`, `low19` | crouches and walls, flown before | 8 of 8 each | 8, met |
| `low20` | walls, never flown before | **6 of 8** | 8, **not met** |
| `walk41` | turning walks | **9 of 12** | 10, **not met** |

So the Pi keeps the program of first38, and the flights with the real Pi wait.

**Both misses of `low20` are the same fault.** As the wearer steps behind the wall their box goes from 534 to 137 px (flight 3) and from 605 to 184 px (flight 5) from one picture to the next. Head row, middle and width stay. The tracker never gives a box to a track of so different a height, so it starts a new person:
- **Flight 3:** the new one was never taken for the wearer by place. The lock stayed on the empty track, the drone stood 2.8 m off with the wearer in plain view, and gave up after 30 s.
- **Flight 5:** taken by place after 1.1 s, but with a trust of 12 instead of 19.5. It ran out after 40 s of "can't tell" with a little "not target" (0.07 on average); let go of, the drone slid down to 1.55 m ([[projects/drone/problems/L19-half-hidden-behind-a-wall-the-wearer|L19]]).

**Built, `shirt_node_first41`** (`tracker_same_head`, off by default): a track that had a box within half a second and finds none of its height takes the one free box with its head row, middle and width, whatever its height; only when nobody else could be meant. 1,258 checks pass. Judged first on the fast simulator ([[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]]), then in Gazebo.

## Record

- Flights and `slots.csv` in `sim/flights/takeoff/`; the tracker's rule: `node/src/vision/tracker.cpp`, pass 1c.

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/problems/L19-half-hidden-behind-a-wall-the-wearer|L19]], [[projects/drone/findings/finding-250-behind-a-wall-the-distance-jumps|finding 250]]
