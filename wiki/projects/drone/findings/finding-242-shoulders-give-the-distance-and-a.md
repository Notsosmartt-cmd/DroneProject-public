---
title: >-
  Finding 242: Shoulders give the distance and a better height when the feet are hidden, in replay
category: projects
tags: [drone, finding, audit]
node: finding
id: 242
number: 242
status: recorded
sources:
  - "conversation"
created: 2026-12-18T22:34:26Z
updated: 2026-12-18T22:34:26Z
summary: >-
  Replayed with exact shoulder points, the shoulders' width removes the false distances at walls and crouches and most of the climbs; sinking is hardly better. Nothing flown, no pose model yet.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 242: Shoulders give the distance and a better height when the feet are hidden, in replay

## What was found

The owner's idea (2026-12-18): when the feet cannot be used, take the wearer's distance from how far apart their shoulders are in the picture. Used only when they face the drone or have their back to it; side-on the program does as today. **In replay, with the simulator's true shoulder points: the false distances are gone and the drone is much less often too high; sinking is hardly better. Nothing has flown, and no shoulder has been found in a real picture yet.**

How it works (`node/src/control/shoulders.hpp`, off, not yet called by the node): the shoulder joints are 0.20 of the person's height apart and 0.81 of it up. Their width gives the distance. The distance and the feet's row give the drone's height when the wearer crouches; the distance and the shoulders' own row give it when a wall hides the feet. While the wearer goes down or up the height is held, then the reading that did not jump is taken.

**The 130 recorded flights the logic was made on** (pictures with the wearer in view; crouch and wall flights without flight 4 of each set, 31 left):

| | today's rule | shoulders, exact | 5% error | 10% error |
|---|---|---|---|---|
| crouch and wall: pictures read over 1 m too far | 534 | 0 | 0 | 120 |
| crouch and wall: distance error, worst 5% | 0.44 m | 0.14 m | 0.36 m | 0.69 m |
| crouch and wall: flights over 0.4 m too high | 26 | 8 | not noted | not noted |
| crouch and wall: flights sinking over 0.3 m | 5 | 4 | 6 | 8 |
| straight line, 46 flights: over 0.4 m too high | 5 | 0 | 0 | 8 |
| turning walks, 48 flights: over 0.4 m too high | 6 | 2 | not noted | not noted |

**Eight flights it had not seen, `low11`, all eight counted:**

| | today's rule | shoulders, exact | 5% error |
|---|---|---|---|
| pictures read over 1 m too far | 207 | 0 | 0 |
| flights over 0.4 m too high | 5 | 1 | 1 |
| most too high | 1.07 m | 0.42 m | 0.48 m |
| flights sinking over 0.3 m | 3 | 2 | 4 |
| most sinking | 0.54 m | 0.52 m | 0.55 m |

So the points must be good to about 5% of the shoulder width. Replay is open loop: the drone's path is as flown, only its estimates differ.

Not done: a pose model that finds the shoulders (its accuracy on the project's pictures, its speed on the Pi), the call from the node, and the flights.

## Record

- `tools/one_button/shoulder_rows.py` (flights and true shoulder points to rows), `tools/one_button/shoulder_replay.cpp` (`sr MODE NOISE FILES`; 1 today's rule, 3 shoulders). Node checks on the Pi: 1,157, 0 failed, two new tests.
- Flights: `sim/flights/takeoff/` low5 to low11, line8 and line9, walk sets.

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/findings/finding-240-the-crouch-rule-flown-as-builds|finding 240]]
