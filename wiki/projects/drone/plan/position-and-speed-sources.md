---
title: >-
  Ground speed, VIO/SLAM and GPS: what each is for
category: projects
tags: [drone, plan, position, gps, vio, slam]
id: position-and-speed-sources
sources:
  - "conversation (the owner, 2026-12-11)"
  - "wiki: plan/slam-proposal, plan/gps-fence-only-design, plan/ground-flow-velocity-proposal"
created: 2026-12-12T04:40:00Z
updated: 2026-12-12T04:40:00Z
summary: >-
  The owner may need all three. What each gives, what it could add to the follow, where it stands and what would start the next step.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Ground speed, VIO/SLAM and GPS: what each is for

**The owner, 2026-12-11: "I may need all three".** So all three stay on the plan. That keeps them open; it does not start the two that are still proposals. The detail is on their own pages; this one says how they fit together.

| | Gives | Where it stands | Page |
|---|---|---|---|
| **Ground speed** | how fast the drone moves over the ground | agreed 2026-12-11; flying in the simulator | [[projects/drone/plan/ground-flow-velocity-proposal]], [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]] |
| **VIO/SLAM** | speed, turning and position from the camera and the motion sensor; SLAM also recognises places it has seen | proposed; nothing built. First step: the timing test on the Pi, no flying, waits for the owner's go | [[projects/drone/plan/slam-proposal]] |
| **GPS** | position in the world, a few metres | used now. Boundary only: proposed, waits for the owner's decision | [[projects/drone/plan/gps-fence-only-design]] |

PX4 blends whichever of these it is given with the Pixhawk's own motion sensor, compass and barometer.

## What VIO/SLAM could add to the follow

The slam proposal said the follow does not need it. That is still so for the basic follow; what was learned on 2026-12-11 shows where it could help:

| In the follow | Could it help? | Why |
|---|---|---|
| The heading swing with GPS off ([[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]]) | likely | it measures turning from the picture and the gyro, not the compass |
| Ground the ground speed cannot read (plain snow, [[projects/drone/findings/finding-121-ground-flow-velocity-holds-on-four|finding 121]]) | likely | it can use trees, walls and fences, not only the ground |
| The level camera seeing little ground ([[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]]) | likely | it uses the upper half of the picture too |
| Holding still and looking round after the wearer is lost | yes | it knows where the drone is and where the wearer was last seen |
| Height, without the wearer's feet ([[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]) | perhaps | only if its scale is right (below) |
| **How far away the wearer is** | **no** | it maps things that stand still and has to ignore a walking person; the distance still comes from the person's box |
| Recognising the wearer | no | that stays with the detector and the shirt checks |

## What stands against it here

- **Steady walking is its weak case.** With one camera its scale comes from changes of speed; at a constant pace it can be wrong by several percent, and a slow follow is mostly that. The ground speed does not have this weakness, so the two complement each other.
- **The wearer fills much of the picture** at 3 m and has to be masked out.
- **The camera:** rolling shutter, and the reports found of that with a Pi camera failed.
- **The Pi:** the detector takes about 2.9 of 4 cores now and the sideways mount keeps it there ([[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]).

## Order

Measured on the real drone, 2026-12-19: what GPS does and how fast it drifts without it, [[projects/drone/findings/finding-273-what-gps-does-in-the-take|finding 273]].

1. Ground speed first: finish the follow with GPS off.
2. The VIO/SLAM timing test on the Pi (the proposal's step 1) when the owner says so. If nothing runs fast enough beside the detector, it stops there.
3. If one passes, score it against the ground speed on the same simulated flights, the follow included, before it is fused.
4. GPS stays on until the follow holds without it; then the boundary-only decision.
