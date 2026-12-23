---
title: >-
  H15: A bump of the throttle while reaching for Land can take over from the autopilot
category: projects
tags: [drone, problem, bench]
node: problem
id: H15
area: bench
status: found
track: software
found_in: bench tests 2026-12-19
sources:
  - "conversation"
created: 2026-12-19T20:58:18Z
updated: 2026-12-19T20:58:18Z
summary: >-
  A bump of the throttle while reaching for Land can take over from the autopilot
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# H15: A bump of the throttle while reaching for Land can take over from the autopilot

## Problem and evidence

The throttle rests at the bottom during the automatic flight. A stick moved faster than `MAN_OVERRIDE_SPD` (1.0 of the stick's half range a second, three samples the same way) switches PX4 to Position mode (`ManualControl.cpp`, `Commander.cpp`, v1.18.0). With the throttle at the bottom that means sinking, at up to `MPC_Z_VEL_MAX_DN`, 1.5 m/s, and the follow stops.

- On the bench on 2026-12-19 the throttle crept from 985 to 1080 and from 982 to 1054 as the owner reached for SC. Put through PX4's rule, the recording (`data/bench-2026-12-19/one_press_131116.csv`, 20 a second) gives 1.1 to 1.4 at 13:45, a quarter of a second before SC, and 1.0 to 1.2 at 14:04: at the limit.
- The recording is slower than the radio's real rate and the drone was not armed, so this says it can happen, not that it did.
- In the simulator a quick throttle movement in the hover and in the follow gave Position mode ([[projects/drone/findings/finding-164-one-button-take-off-works-in|finding 164]]).

## Fix

On the owner's card now: hands off the sticks; if it sinks by itself, SC up. To weigh: a higher `MAN_OVERRIDE_SPD` (the bumps stay under 1.5; a real grab of the throttle measured 2.9 to 17), flown in the simulator first, then loaded with the owner's yes.

## Test and pass mark

The recorded bumps, played into the simulated follow, do not end it; a quick full stick movement still gives the pilot control; SC up right after a bump lands it.

## History

- 2026-12-19: found while writing the owner's field card; not changed before the first flight.
- 2026-12-19, 16:35: the owner asked for tight limits to be loosened. `MAN_OVERRIDE_SPD` 2.0 is ready in `data/bench-2026-12-19/stick-takeover.params`: above the bumps (1.4), below a real grab (2.9). On the Pixhawk since 16:45, read back and saved; before it: `data/bench-2026-12-19/pixhawk-before-stick-162305.params`. Not flown in the simulator.
- 2026-12-19, 18:03: **it happened, with the limit at 2.0:** the throttle, 18% up at the press, was let down at 2.2 a second and ended the take-off before the motors lifted ([[projects/drone/findings/finding-272-the-first-automatic-take-off-hover|finding 272]]). The radio's looser rule of the same day (a press counts up to 20%) lets this in. To weigh: a limit nearer 3, or holding the press until the throttle is down. For now: throttle to the bottom before SE.
- 2026-12-19, 18:20: `MAN_OVERRIDE_SPD` **3.0** on the Pixhawk, the owner's yes, read back and saved (`data/bench-2026-12-19/stick-takeover-3.params`; before it: `pixhawk-before-stick3-180913.params`). Above the 2.2 of 18:03. Not flown yet, not in the simulator either.
- 2026-12-20, 12:33: flown with 3.0: two minutes, no stick took over ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]). A wanted grab was not tried.
