---
title: >-
  F1: The follow's limits were set for 9 m
category: projects
tags: [drone, problem, follow]
node: problem
id: F1
area: follow
status: in-progress
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-081-one-profile-for-the-camera-the]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T11:56:37Z
summary: >-
  Today's limits were set for 9 m (30 degrees a second of turn, 0.5 m/s backward, 0.5 m/s2, a 0.5 m dead band). First ladder, 2026-12-09 (finding 81; the colour check as identity, PC speed, 2 runs a set): the 2 m and 3 m rungs failed in every run, the drone closing to 0.3-0.5 m and
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F1: The follow's limits were set for 9 m

**Status:** in-progress (in band 76-83% after R006; mark 90%) · **Area:** follow · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

Today's limits were set for 9 m (30 degrees a second of turn, 0.5 m/s backward, 0.5 m/s2, a 0.5 m dead band). First ladder, 2026-12-09 (finding 81; the colour check as identity, PC speed, 2 runs a set): the 2 m and 3 m rungs failed in every run, the drone closing to 0.3-0.5 m and 1.2-1.3 m when the person stopped (F2); the 4 m rung with the near limits lasted both runs, never under 2.4 m, in band 83-89% against the mark of 90%; with today's limits at 4 m the distance lags (in band 70%)

## Fix

The profile's near limits as a start (`follow.near_limits`: 60 degrees a second, 1.5 m/s backward, 2 m/s2, 0.2 m dead band, gain 0.8), then tuned rung by rung, far to near

## Test and pass mark

Each rung of the profile, 5 runs of 3 minutes at the Pi's speed: the distance inside the rung's band 90% of the time from arrival, never under its floor, no switch

## Options from research

From [[references/drone-close-follow-height-and-distance-research|the close-follow research page]], none tried yet:

1. A smaller dead band and a slow integral term on the distance error, to take out the 0.4 m the drone hangs back when the person walks steadily.
2. A higher forward speed for the first seconds after the person sets off, so it does not fall behind on restarts.
3. A stop-aware filter for the person's motion (a stationary model beside the constant-speed one) in place of the 1.5 s straight-line fit, so the forward speed follows starts and stops sooner.
4. Tune at the one working distance only (2.5 m behind, 2 m up), not distance by distance.

## History

- [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]]: the fade now starts 0.3 m inside the set distance and forward speed keeps braking room. In band 76-83% (R004: 65%), distance held 2.6-2.7 m for a set 2.5 m, range read to 0.1 m. The mark of 90% is not met; what is left is the time after a stop and a restart.
- [[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]]: a smaller dead band, a slow correction, a short fit, a feet offset and faster catching up, all at once: no steadier (56-70%) and the gap worse. Rejected as a bundle; it showed the drone slowing at the set distance and chasing afterwards.
- 2026-12-09: options from web research added (the close-follow research page).
- [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]]: at 2.5 m behind with the near limits the distance is in band 65% of the time (mark 90%). Walking steadily the drone sits about 0.4 m beyond the set distance, and it falls behind when the person sets off again (28% of the time beyond 3.2 m). To tune at this one distance: the dead band, the gain, the forward speed cap on restarts.
- Entered 2026-12-09 from the roadmap's register (state then: first ladder flown 2026-12-09 (finding 81)).
- 2026-12-10: the goal's limits written into `node/config/sim.conf` and `bench.conf` by `tools/flight_profile.py --sync` (`--check` compares them). Until then the files held the goal's distance, 2.5 m, with the limits set for 9 m and no gap protection, the pairing that came within 0.5 m of the person in round R004; only the test scripts passed the goal's limits. The 9 m limits are kept in the profile as `far_limits` for the baseline rung and the comparison sets.
- 2026-12-10 01:52-01:58: checked by flight with no limits passed, the config file's own (`lad_r25_conf`, 2 runs, `tools/audit/results/2026-12-10/chain_conf/`): distance held 2.7-2.8 m, nearest 1.1 m on a stop, in band 67-72% (73-83% in rounds R006 and R007 with the same limits passed on the command line; 2 runs each). The second run ended at 45 s at the course's crossing, as in those rounds (L9).
- 2026-12-10: where the band is lost, measured ([[projects/drone/findings/finding-099-in-the-close-follow-a-120|finding 99]]): the dead stop (6-7% under) and the turn-back (17% over, trailing 4.1-4.6 m for 3-4 s).
- 2026-12-10 (round [[projects/drone/rounds/R023-no-backing-away-from-a-departing-person|R023]]): the band is lost at each corner, about 1.5 s under (closing to 1.1 m as the person slows) and 2-3 s over (4.1-4.7 m as they set off). Holding instead of backing gave no gain (in band 77-80%). Next: the fade of the person's speed only when it is falling.
- 2026-12-10 (rounds R020b-R024 read together): the band does not depend on the frame rate. The follow at the PC's speed (Gazebo camera at 30 frames a second, the node taking frames as fast as the 640 px detector allows) and at the Pi's (one frame every 0.13 s plus 0.2 s of delay) gives the same 77-82% in band and the same 4.5-5.1 m overshoot. What sets the overshoot: the person's speed is fitted over 0.5 s (short fit) and 1.5 s (long), the forward acceleration is capped at 2 m/s2, and the camera turns first at each corner. The ground-flow proposal measures the drone's own speed, not the person's, so it answers F9 (GPS error), not this.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-081-one-profile-for-the-camera-the|finding 81]]
