---
title: >-
  Finding 257: With the real Pi in control five of five with either torso classifier
category: projects
tags: [drone, finding, audit]
node: finding
id: 257
number: 257
status: recorded
sources:
  - "conversation"
created: 2026-12-19T11:31:25Z
updated: 2026-12-19T11:31:25Z
summary: >-
  first42 on the real Pi at true speed: 5 of 5 with the torso classifier on the drone today, 5 of 5 with the new one. Every picture kept, shirt check 33 to 38 ms, 45 C at most. At 1.4 m/s it sat at the edge of too far for 13 s.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 257: With the real Pi in control five of five with either torso classifier

## What was found

The program of first42 on the real Pi in Gazebo's loop, with its own settings file and the flight package's, 2026-12-19, 06:00 to 06:30. The simulator kept the Pi's time (0.97 to 1.02; [[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]).

| | `low_pi1`: today's torso classifier | `low_pi2`: the new one |
|---|---|---|
| Straight line, 0.8 m/s | good | good |
| Straight line, 1.4 m/s | good, but too far for 13.6 s | good, but too far for 12.8 s |
| Crouch | good | good |
| Wall, 1.2 m | good | good |
| Wall and crouch | good, lowest 1.64 m | good, lowest 1.64 m |
| "Can't tell" on the one followed | 38 to 69% | 0 to 32% |
| Shirt check, middle | 33 to 37 ms | 33 to 38 ms |
| Longest gap between pictures | 0.07 s | 0.14 s |
| Hottest, throttled | 44 C, never | 45 C, never |

- The marks of these sets (all still following, none touched, never under 1.6 m, nearest 1.0 m): **5 of 5 and 5 of 5, met.** The flights at 1.4 m/s would miss the straight line's own mark, at most 10 s too far ([[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]).
- Before them, 25 flights of `low_pi1` with the simulator 7% slow: 25 good. Not counted.
- The drone's own settings still name today's torso classifier; the new one was named in the cases of `low_pi2` only.

**After the switch, 09:05 to 09:33.** The owner's yes; `bench.conf` names the second torso classifier (f0b3df1). Program of first47, nothing named in the cases, the simulator at 0.986 to 0.999 of true time:

| Set | What | Good |
|---|---|---|
| `low_pi5` | two straight lines, crouch, wall, wall and crouch, a wall of 1.35 m | **6 of 6** |
| `low_pi4` | two straight lines and a crouch with `follow_brake_react_s` 0.4 | **3 of 3** |

At 1.4 m/s the longest time too far was 6.8 s, with 0.4 s to react 3.6 s ([[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]).

## Record

- `sim/flights/takeoff/low_pi1`, `low_pi2`, with the Pi's own logs and `pi_after.txt`.
