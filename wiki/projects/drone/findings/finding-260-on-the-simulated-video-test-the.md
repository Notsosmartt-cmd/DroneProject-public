---
title: >-
  Finding 260: On the simulated video test the new torso classifier holds the lock in 98 percent of the frames, and version 3.7's crops are no nearer to the real ones
category: projects
tags: [drone, finding, audit]
node: finding
id: 260
number: 260
status: recorded
sources:
  - "conversation"
created: 2026-12-19T13:51:06Z
updated: 2026-12-19T13:51:06Z
summary: >-
  Turning walks, 400 fast flights: 103 end too far for over 10 s, 48 with a close pass. At a loss the wearer is 2 degrees off the middle, 1.7 m away, and the drone turns on past them. A new search and more room for catching up: unseen walks 52 to 56% good, passes 14.6 to 10.0%.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 260: On the simulated video test the new torso classifier holds the lock in 98 percent of the frames, and version 3.7's crops are no nearer to the real ones

## What was found

Asked by the owner on 2026-12-19: why does the drone fail when the wearer turns? Fast simulator, new torso classifier; what others do: [[references/drone-follow-when-the-person-turns-prior-work|prior work]].

**Which way it fails**, 400 flights of `walkg3`: too far for over 10 s in 103, the height off at the end in 84, a pass under 1 m over the head in 48.

**The turn itself** (263 times they came within 1.2 m; middle values):
- They turned 3.1 m away while the drone came on at 1.5 m/s.
- The drone closed 1.1 m of the gap, they 1.0 m.
- The drone wanted to stop 0.6 s after the turn began and had stopped after 1.1 s. They were there after 1.9 s.

**After it** (76 losses of over 4 s):
- When they were lost they stood **2 degrees off the middle of the picture, 1.7 m away**, often still in it.
- Half a second later the drone began its look right round, at 40 deg/s, past them. Back in the picture they were followed within 0.5 s; it took 10 s in the middle until they were.
- Two rules did it: lost in the middle counts as no side to turn to; and somebody in view was not kept in view unless the shirt check had answered "can't tell".

**A wrong turning on the way:** a prediction of where they walk on to (`walk_on.hpp`) alone changed nothing, since they were not behind the drone but in front of it.

## What was built (off by default)

- `stay_with_s` (first49): somebody in view who is not ruled out is not turned away from, up to 4 s.
- `walk_on_deg_s` (first48): out of view, turn to where they must be by their last second of walking; the look right round only when they are not there.
- With them: `follow_catch_floor_m` 2.2 (more room for catching up), `follow_brake_react_s` 0.3, backing away only within 3 m of a turn.

| | As it is | New |
|---|---|---|
| `walkg3`, the walks for choosing, 800 to 1,000 flights | 52% good, 15.4% passes | 62%, 10.2% |
| **`walkg4`, never used to choose, 240 flights** | **52%, 14.6%** | **56%, 10.0%** |
| Nearer than 1 m there | 30% | 26% |
| Too far for over 10 s there | 27% | 31% |
| Straight line, crouches, walls | 100% | 100% |
| Back to the drone at the start | 94% | 100% |

On `walkg4` flight by flight: good only before 36, only now 46; 1.1 standard errors, so the gain in good flights may be chance. **Not solved.** In Gazebo: `walk46` against `walk45`, `line22`, `low31`, being flown.

What is left is mostly rocking: the drone follows but brakes hard and hurries again, 4 to 6 m behind. With a braking room of 1.9 m for all speeds the passes go down to 3.9%, and the straight line to 59%.

## Left to try

- Keep to one side of their way instead of behind (PX4 circles, DJI users do it by hand). Their coming back then passes beside the drone.
- A little more distance with more speed: 2.5 m when slow or standing, about 3 m at 1.4 m/s, within the range of 1.8 to 3.2 m (the owner, 2026-12-19: 2.5 and 2 m stay the goal, small departures are fine).
- Answer the braking and the hurrying with one smooth rule, not five that switch.
