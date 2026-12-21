---
title: >-
  Finding 287: With the real lens a follow at 4 m loses the wearer seldom; at 2.5 m they slip under the picture
category: projects
tags: [drone, finding, audit]
node: finding
id: 287
number: 287
status: recorded
sources:
  - "conversation"
created: 2026-12-21T09:18:23Z
updated: 2026-12-21T09:18:23Z
summary: >-
  With the real lens a follow at 4 m loses the wearer seldom; at 2.5 m they slip under the picture
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# Finding 287: With the real lens a follow at 4 m loses the wearer seldom; at 2.5 m they slip under the picture

*2026-12-21, 04:07 to 04:18, fast simulator, branch `follow-fixes` (build `fol4`), the session of the drone's state asking. The lens at its real place (`FAST_MOUNT` 1.0, `camera_pitch_deg` 1.0), GPS, the shirt refused as on the real clips, 672 flights an arm (seeds 1-12), each distance judged by its own band (asked +-0.7 m, `FAST_BAND_LO/HI`). Problems [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]], [[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]]; [[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]].*

## What was found

**The fast simulator lost a wearer partly below the picture far less often than the drone does** (nobody detected nearer than 2.5 m: 23 to 38% against 80% in flight 43; 2.5 to 3 m: 9 to 14% against 58%). Fitted to flight 43, `FAST_CUT_LO` 0.10 and `FAST_CUT_HI` 0.40: losses from a tenth of the body cut off, nobody at four tenths, drawn about every 0.7 s. It then gives 94 / 47 / 24 / 13% against the real 80 / 58 / 11 / 4%: a little hard on 3 to 4 m. All figures below have it.

| Follow distance | Rehearsal walks | Straight walks | Crouches and walls | Turning walks | Held to the end, straight | Touched, turning walks |
|---|---|---|---|---|---|---|
| 2.5 m (today) | 17% | 15% | 14% | 5% | 73% | 26% |
| 3.0 m | 65% | 57% | 32% | 13% | 92% | 27% |
| 3.5 m | 86% | 81% | 43% | 19% | 95% | 22% |
| **4.0 m** | **94%** | **92%** | **65%** | **24%** | **96%** | **18%** |

- **Farther is far better** with the lens where it is: the wearer stays in the picture, as finding 286 found on the real flight.
- **The three fixes of [[projects/drone/findings/finding-285-three-follow-fixes-with-the-real|finding 285]] change little here** (at 3.0 m somewhat worse in the rehearsal walks, 65 to 44%).
- **Touches are all in the turning walks**, where the wearer walks back past the drone: from about 2.5 m they are below the picture, the drone does not see them come, and they pass 0.1 to 0.2 m under the lens. None in the other sets. The field card already rules that walk out; a rule for it is still wanted.
- **No climb on a loss from near by** (`escape_lost_near_m` 0): no change, because that climb acts within 1.5 m and the wearer is lost at about 2.5 m. The climbs of flight 43 come from the closing distance before the loss.

## Limits

The fast simulator's errors were recorded at the planned lens angle; the losses under the picture are fitted to one flight. To be flown in Gazebo with the lens at its real place before anything goes on the drone. The follow distance is the owner's choice ([[projects/drone/plan/follow-goal|the follow goal]]).

## Record

Branch `follow-fixes`: `tools/fast_sim/world.cpp` (`FAST_BAND_*`, `FAST_CUT_*`), `node/src/main.cpp` (`escape_lost_near_m`). Scripts in the session.
