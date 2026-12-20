---
title: >-
  Finding 285: Three follow fixes with the real lens in Gazebo: 14 of 24 against 12, no touch, no engage after landing
category: projects
tags: [drone, finding, audit]
node: finding
id: 285
number: 285
status: recorded
sources:
  - "conversation"
created: 2026-12-20T22:07:28Z
updated: 2026-12-20T22:07:28Z
summary: >-
  Three follow fixes with the real lens in Gazebo: 14 of 24 against 12, no touch, no engage after landing
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 285: Three follow fixes with the real lens in Gazebo: 14 of 24 against 12, no touch, no engage after landing

*2026-12-20, 16:28 to 17:07, sets `fix2_now` and `fix2_eased`: 24 walks drawn from line22, walk53 and low33 with new seeds (8 straight, 12 turning, 4 crouches and walls), the lens at its real place (`camera_tilt` 9.4), the chip's turned detector and the box shift, the drone's settings since 15:20, GPS; build `shirt_node_fol2`, branch `follow-fixes`. Problems [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]], [[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]], [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]].*

## What was found

`fix2_eased` adds three settings, all off by default: `approach_feet_or_shoulders` (towards the wearer on a shoulders' distance less than 0.35 s old while the feet are out of the picture), `escape_agreeing_gap` 0.3 (the climb out of the way is given the feet's distance when width disagrees with feet and body height that agree), `engage_in_air_only`.

| | As the drone is | With the three |
|---|---|---|
| Good: all | 12 of 24 | **14 of 24** |
| Straight walks / turning walks / crouches and walls | 6 of 8 / 2 of 12 / 4 of 4 | 7 of 8 / 4 of 12 / 3 of 4 |
| In 1.8 to 3.2 m, middle of the flights | 50% | **64%** |
| Touched | 1 | **0** |
| Nearer than 1 m / under 1 m over a head | 4 / 3 | 4 / 3 |
| Climbs out of the wearer's way | 32 | 25 |
| Engaged again after the landing | 12 | **0** |

Of the walks whose verdict differs, five favour the fixes (all by shorter times too far) and three the drone as it is (one crouch too near for 11 s). A modest gain, nothing less safe.

**What the fast simulator says about the lens** (672 flights an arm, the same program): the lens tilted back to 22 degrees on the frame 74% good against 37 to 44% at its real place (0 to +1 degrees against the Pixhawk's level), touches 0.3 against 1.0 to 1.6%. The fixes above at the real place: 46 to 50%.

## Limits

24 flights an arm. The fast simulator's errors were recorded at the planned lens angle. Nothing of it is on the drone.

## Record

Branch `follow-fixes` (worktree `worktrees/follow`); `tools/fast_sim/geometry.hpp` `FAST_MOUNT`; cases `fix2_now.json`, `fix2_eased.json`, `f26_air.json`.
