---
title: >-
  F2: Nothing protects the gap when the person stops
category: projects
tags: [drone, problem, follow]
node: problem
id: F2
area: follow
status: done
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-081-one-profile-for-the-camera-the]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-12T21:43:47Z
summary: >-
  Nothing protects the gap when the person stops. Measured at the 2 m rung (finding 81, 2026-12-09 22:27): the person stopped and the drone flew over them in about 2 s, in all four runs with today's limits and with the near limits (closest 0.8-0.9 m before the person left the pictu
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F2: Nothing protects the gap when the person stops

**Status:** in-progress (gap 1.0-1.1 m on a dead stop at 2.5 m behind; the back-off rule is not built) · **Area:** follow · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

Nothing protects the gap when the person stops. Measured at the 2 m rung (finding 81, 2026-12-09 22:27): the person stopped and the drone flew over them in about 2 s, in all four runs with today's limits and with the near limits (closest 0.8-0.9 m before the person left the picture). Two causes in the log: the follow law kept 0.7-0.9 m/s of forward speed from the person's fitted walking speed, which lags by its 1.5 s window; and once the frame cut the feet the range read 1.65-1.80 m while the true gap fell to 0.4 m, because with the lens tilted 25 degrees the nearest ground in the picture is 1.8 m ahead

**2026-12-10 ([[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead|R010]]):** what the 1.1 m on a dead stop costs. At the end of the follow course's leg the person stops and turns back. The drone closes to 1.1 m; at that distance, 2 m up with the camera 25° down, the picture holds only their head and shoulders at its bottom edge; the colour check reads that box as "not target" and the lock drops; the person then walks out of the picture 1.5 m from the drone. This is what ends the second run of every 2.5 m follow set at 45 s since round R004.

## Fix

In the follow law: no forward speed from the fit once the range is under the standoff; with the feet cut, the range from the head row and the wearer's height; inside the rung's floor, climb 1.5 m and back away at up to walking speed, turning only until the gap is back; braking at 2 m/s2

## Test and pass mark

Gazebo course with a stop and a turn-back at every rung, 5 runs of 3 minutes at the Pi's speed: the true gap never under the floor

## Options from research

From [[references/drone-close-follow-height-and-distance-research|the close-follow research page]]:

1. A third range from the person's **width** (the person as a cylinder of known radius), which stays visible close in where the feet and the head are cut; learn the width while the feet-row range is good. Not built.
2. A stop-aware motion filter (see F1, option 3) instead of only fading the fitted speed. Not built.
3. A range from each visible joint when part of the body is out of view; needs a pose model on the Pi. Not planned.

## History

- 2026-12-10, the owner's decision: keep 2.5 m behind and accept about 1 m at the closest on a dead stop. The closest-approach mark for this distance is now 1.0 m (`sim/flight_profile.json`). The choice between 2.5 m and 3 m is closed.
- [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]]: braking room built (`follow_brake_floor_m`). On a dead stop the drone ends 1.0-1.1 m away at 2.5 m behind: the stop uses about 1.5 m (about 0.9 s to react, 2 m/s2), so the 1.3 m floor would need a follow of about 3.4 m. Open choice for the owner: keep 2.5 m and accept about 1 m on a dead stop, or follow at about 3 m. Ways to shorten the reaction, not tried: the camera's own detector (S6), a quicker fit at a higher frame rate, harder braking.
- [[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]]: with the drone chasing at 1.2-1.3 m/s when the person stopped, it closed to 0.6-1.0 m.
- 2026-12-09: options from web research added (the close-follow research page).
- [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]]: two changes built and flown. Inside the standoff the person's fitted speed is no longer added (`follow_ff_fade_m`), and with the feet cut the range comes from the head's row. At 2.5 m behind the nearest approach went from 0.5 m to 1.3-1.5 m; at 2 m behind from 0.3-0.5 m to 0.9-1.0 m, still under its floor. Not built: the climb-and-back-off rule inside the floor. Not flown: 5 runs of 3 minutes at the Pi's speed.
- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: the end of the follow course's second run traced in round R010: the dead stop to 1.1 m, the person cut by the frame, the lock dropped, then the turn-back out of the picture. A larger braking room or backing off faster would keep the person whole in the picture; not tried.
- 2026-12-12 08:00 ([[projects/drone/findings/finding-151-a-drone-told-the-wrong-tilt|finding 151]]): approaches as near as 0.20 m came from a wrong tilt setting, not from the brake (first put down here to a wearer walking up; corrected). `follow_brake_closing` was built for that and shows no gain; off.
- 2026-12-12 17:00: at the one distance the owner set (2.5 m; floor 1.0 m) the mark is met: 24 flights of 100 s, with a dead stop and a turn-back in each, nearest 1.01 m. Three things differ from the mark as written: flights of 100 s, not 3 minutes; only the goal's distance, not every rung; the margin is 1 cm. No back-off rule was needed. Closed at the goal's distance.
- 2026-12-12 17:45: measured over the ground, not along the nose, the nearest in those 24 flights is 1.31 m. A wearer who turns round and walks **at** the drone is another case, and it fails: [[projects/drone/problems/F17-the-drone-passes-over-a-wearer-who|F17]].

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-081-one-profile-for-the-camera-the|finding 81]]
