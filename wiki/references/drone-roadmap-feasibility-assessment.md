---
title: >-
  How feasible each roadmap checkpoint looks on the evidence compiled so far (an assessment of 2026-12-10, not a status)
category: references
tags: [drone, roadmap, feasibility, assessment, hide-and-seek, gps-denied]
sources:
  - conversation:2026-12-10
  - "local: STATUS.md, docs/STAGED_PLAN.md, the work orders, and the research pages of 2026-12-10"
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Checkpoints 1 to 3 (follow, house patrol, search in the open) look feasible with ordinary build work left; checkpoint 4 is measurements that decide the rest; checkpoints 5 to 7 under the trees look feasible only in reduced form (slow, trunk-sized obstacles, edges and clearings, short flights). Flying with GPS for the fence only is unproven and rests on a camera velocity that nobody has shown on this camera.
provenance:
  extracted: 0.4
  inferred: 0.55
  ambiguous: 0.05
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# How feasible each checkpoint looks (assessed 2026-12-10)

> A judgement on the evidence in this vault on 2026-12-10, written on the owner's question. **It is not the status** (`STATUS.md` is) and not a roadmap (`docs/STAGED_PLAN.md` is). Nothing has flown. Ratings are this page's inference.

| Checkpoint | Looks | What supports it | What stands in the way |
|---|---|---|---|
| **1. Follow in the open** (Stages 0 to 6) | **Feasible** | The node, detector, lock and close follow pass in simulation, with the Pi in the loop; the Pi's speed gate passed; the Pixhawk passed a props-off kill test | Ordinary build work: two props of the other direction, the serial lead, the camera and its mount, prop guards, weighing, failsafe checks, hand-flying practice (minutes logged against a 3 hour aim). Open follow and lock problems in the software list |
| **2. House patrol** | **Feasible on GPS;** unproven with GPS for the fence only | PX4 already flew the lap in the site world; one lap is about 2.2 minutes at 1.5 m/s | Remote ID and the airspace check for the address; wires and branches at patrol height; for fence-only GPS, the camera velocity below |
| **3. Search and find in the open** | **Feasible** | The detector finds the target in 97 to 99% of frames at 8 to 12 m on the video test; the states build on the existing lock | A data version for far, still, crouched and half-hidden targets (crouching targets are missed twice as often today); flight time |
| **4. Forest readiness** (measurements) | **The work is feasible; its results are open** | All of it is free measurement and simulation | GPS under trees (5.45 m rms in the simulator's preset from published figures); a camera position from full VIO looks unlikely to pass on this camera (every report found of VIO on a Pi rolling-shutter camera failed); trunk sensing is unmeasured on the Pi |
| **5. Follow among obstacles** | **Feasible in reduced form** | At 0.5 m/s the stopping distance is about 0.4 m; the wearer walks the path first, so the drone follows a way a person has just cleared | No single-camera method sees twigs; trunk sensing trained on renders dropped sharply on real trees in the one study read; height hold near branches |
| **6. Forest patrol** | **The weakest: feasible only in parts** | The route may slide inside the boundary; the brake and step-aside layers from checkpoint 5 | One round at 0.5 m/s is about 4 minutes against 3 to 4.8 minutes of usable battery (estimates); nobody walks ahead, so twigs meet the drone first; the 7.7 m neck is narrower than GPS error plus margin |
| **7. Hide and seek** | **Feasible in the roadmap's reduced form** (edges, clearings, or above the trees when bare) | Checkpoints 1 to 3 supply the search, the find and the follow | The full under-the-trees version needs 4 to 6 to pass |

## The three things that limit the most

1. **Flight time:** 4 to 6 minutes is an estimate for a smaller pack; the pack in hand is untimed. Every forest figure above depends on it.
2. **Thin branches:** outside what any single camera is shown to see. Speed, route, guards and the pilot carry it.
3. **The camera for GPS-free flight:** a rolling shutter, no sync pin, an IMU on the other end of a serial link. The proposed way round it is a velocity, not a position ([[projects/drone/plan/gps-fence-only-design]], [[projects/drone/plan/ground-flow-velocity-proposal]]).

## GPS for the fence only

Feasible on paper in PX4 v1.18 (every setting exists in the source), flown by nobody found. It rests on a camera velocity good enough to fuse; if that fails, GPS goes back into the estimate and the checkpoints above keep their ratings.

## History

- 2026-12-10: page made on the owner's question about the roadmap's feasibility.
