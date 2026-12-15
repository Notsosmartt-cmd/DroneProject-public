---
title: >-
  S8: GPS and height errors are not in the loop
category: projects
tags: [drone, problem, simulator]
node: problem
id: S8
area: simulator
status: done
lane: Gazebo
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T23:41:40Z
summary: >-
  The simulated GPS is near perfect unless the error presets are on, and they live in a separate PX4 copy; height error is not modelled
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S8: GPS and height errors are not in the loop

**Status:** open (presets built, not in the chain) · **Area:** simulator · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The simulated GPS is near perfect unless the error presets are on, and they live in a separate PX4 copy; height error is not modelled

## Fix

One follow set per round with the open-sky preset; a height error with it

## Test and pass mark

The follow rungs pass with the presets on

## Options from research

From [[references/drone-gps-for-boundary-only]] (PX4 v1.18.0 source read 2026-12-10), none tried yet:

1. **Raw-GPS fence with camera position for control:** `GF_SOURCE` 1, `EKF2_GPS_CTRL` 0, `EKF2_EV_CTRL` on, the global origin set by command so Hold and Return still run. Flown in the simulator with the simulator's true odometry (plus noise, delay and drift) as the vision input and the under-trees GPS preset as the boundary GPS. No document or flight report shows the combination.
2. **Checks that belong with it:** the fence does nothing until a global position has been published once (v1.18.0); the origin command works through MAVSDK; Hold and Return stay available with GPS fusion off; the node's follow still works.
3. The camera-position estimate itself is a separate, larger piece: [[references/drone-camera-position-vio-on-pi4-for-px4]].

## History

- 2026-12-10: options from research added ([[references/drone-gps-for-boundary-only]]).
- Entered 2026-12-09 from the roadmap's register (state then: presets built, not in the chain).
- 2026-12-10 06:27-06:37 (queue round `r017`, `tools/audit/results/2026-12-10/chain_r017/` not scored): with the presets set at start-up PX4 refused to fly. Under trees it never set home ("GPS PDOP too high"); in the open it failed "GPS vertical position drift too high" and denied arming in 2 of 3 runs, and the run that flew held 10 m from the person with a range on 21% of frames. The sets now switch the preset on 10 s after the first arming (`GPS_ZONE_LATE`, as a real drone gets its fix before take-off); queue round `r017b`.
- 2026-12-10 08:08-08:25 (round `r017c`, scored 13:08, `tools/audit/results/2026-12-10/chain_r017c/`): the presets switched on 10 s after the first arming, PX4 started with `SIM_GPS_ZONE=0`. Open ground: run 1 never locked in 150 s (the person stayed 18-21 px tall at the top of the frame), run 2 locked at 9.3 m, closed to 2.1 m in 4 s while its height rose from 2.06 to 2.54 m (the node's height estimate 2.07 to 2.22 m, bias estimate 0.36 m), lost the person off the bottom of the frame and stopped; run 3 never entered Offboard. Under trees: run 1 lasted 4 s, the others never entered Offboard. Without the presets the same follow lasts 3 of 3 (R020). Not settled: whether the losses come from the GPS error or from the runs' start (each failed run puts the next out of step with the walking figures); next, one run per PX4 start so every run begins with the course.
- 2026-12-10 18:08-18:40 (round R022): one run per PX4 start; without the error 2 of 2 lasted, with it 0 of 6 (three never locked, three lost after 5-78 s). Settled: the follow as built fails under GPS error ([[projects/drone/findings/finding-108-under-gps-error-the-follow-fails|finding 108]]); the error is in the loop, the fix is the options above.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
