---
title: >-
  Seeing obstacles from one camera here: the options, what the research says each can and cannot do, and what to try first (notes for checkpoints 4 and 5)
category: references
tags: [drone, obstacle-avoidance, monocular, forest, trunks, braking, raspberry-pi-4, imx500, research]
sources:
  - conversation:2026-12-10
  - "local: docs/STAGED_PLAN.md, checkpoint 4 item 4 and checkpoint 5"
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  What one camera on a Pi 4 can realistically do for trunks and branches: no source shows any single-camera method reliably seeing twigs, so the target is trunk-sized obstacles at 0.5 m/s with the residual risk handled by speed, route, prop guards and hand-back. The brake has to be in the node because PX4's collision prevention does not act on Offboard setpoints. Try the no-training cues first.
provenance:
  extracted: 0.4
  inferred: 0.55
  ambiguous: 0.05
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Seeing obstacles from one camera here

> Options and evidence, not a plan and not a second roadmap: the steps and gates stay in `docs/STAGED_PLAN.md` (checkpoint 4 item 4, "Seeing obstacles on the Pi 4", and checkpoint 5). The research behind this page: [[references/drone-monocular-depth-networks-on-small-hardware]], [[references/drone-monocular-obstacle-cues-flow-geometry-learned]], [[references/drone-camera-position-vio-on-pi4-for-px4]], [[references/drone-gps-for-boundary-only]]. Most of what follows the research summaries is this wiki's inference and is marked so.

## What the research says, in six points

1. **Nothing sees twigs reliably.** No source shows a single-camera method that does, and in the one stereo under-canopy study every difficult-forest flight needed an emergency stop, with thin dry branches causing the stops and the one failure. The design target is therefore trunk-sized obstacles; thin branches stay a residual risk handled outside the vision (see the end).
2. **The brake is the node's job.** In the installed PX4 v1.18.0 the collision-prevention code is called only from the manual Position-mode stick path, so it does not slow the node's Offboard velocity commands ([[references/drone-gps-for-boundary-only]]).
3. **A trunk dead ahead is the hard case for flow.** Optical flow is smallest along the direction of flight (the focus of expansion), a weakness named in every flow paper read. Growth of the object in the image (looming) helps as it gets close.
4. **The Pi 4 has no measured dense-depth or trunk-network result.** The only Pi 4 depth numbers are 1.5 to 3.4 MB relative-depth networks from a challenge, at 10 to 27 FPS at 640 by 480, trained on other scenes. Depth Anything and the metric networks have no Pi 4 figure; one metric network took about 7 s a frame.
5. **The camera chip is small.** The AI Camera's chip has about 8 MB for a model and its working memory; YOLO11n person detection at 640 uses 7.17 MB of it. No depth model exists for it; small segmentation models are the nearest thing. Whether two networks can share it was not found. The camera is not here yet (problems H5, S6).
6. **Rendered training loses a lot on real trees** in the one close study (trunk segmentation 0.753 simulated to 0.147 real), so a trunk network trained only on the project's renders cannot be trusted until flown and carried tests score it.

## How far it takes to stop (my arithmetic, assumptions marked)

Stopping distance is speed times reaction time plus speed squared over twice the braking. With an **assumed** 0.6 s from picture to the autopilot responding (about 0.33 s between updates at the plan's 3 updates a second, plus processing and response) and an **assumed** 1 m/s² of braking:

| Speed | Distance to stop |
|---|---|
| 0.5 m/s (the proposed speed under trees) | about 0.4 m |
| 1.0 m/s | about 1.1 m |
| 1.5 m/s (the follow's cap in the open) | about 2.0 m |

The plan's gate (a trunk 10 cm or wider reported by 4 m) leaves a large margin at 0.5 m/s and about a 2 m margin at 1.5 m/s. These are estimates; the real numbers come from the hover and brake logs.

## The options

| Option | What it gives | Evidence for this hardware | Main weakness |
|---|---|---|---|
| A. Trunk boxes from a detector, range from where the trunk meets the ground or from its width | direction and range of each trunk, like the person detector | detectors already run on the Pi and the chip; no measured ranging error at drone height; ground-plane range errors are large for small pitch error (about minus 8% to plus 10% at 10 m, my calculation); trunk diameters differed 17 against 28 cm between two stands, so tape-survey the real ones | trained on renders it may fail on real trees; undergrowth hides the base and makes the range too long |
| B. Looming or expansion of tracked features | "something ahead is growing fast", no training | Lucas-Kanade tracking ran 36.6 to 51.7 FPS at 384 by 288 on a Pi 4 (feature count not stated); no learned-flow or dense-flow Pi 4 timing | weak straight ahead and in low texture; the drone's own turning must be removed using the gyro (inference); flow-only avoidance reached 70 to 83% in small rooms |
| C. Small relative-depth network with scale from the camera height | a coarse depth map | 1.5 to 3.4 MB networks reach 10 to 27 FPS on a Pi 4; scale from the known camera height (problem F4 already makes the height from the picture) | relative depth not metric; branches come out thick or missing; trained on non-woodland data |
| D. Segmentation on the camera chip (free space or trunk mask) | a mask per frame without using the Pi's cores | a 1.3M-parameter model ran in 14.3 ms on the chip; a 320 by 320 segmentation model is in Raspberry Pi's zoo | shares 8 MB with the person detector; camera not here; sim-to-real drop |
| E. Sparse points from visual-inertial odometry | obstacle points as a by-product of position | none on a Pi 4 | weak parallax at slow speed; thin objects unmappable; needs the unproven VIO |
| F. A learned steering policy | direct steering and collision probability | no Pi-class onboard flight found; DroNet's flights used an offboard PC | failure modes unknown; needs flight data |

## What to try first (inference, within the plan's order)

1. **A swappable interface in the node:** nearest-obstacle distance per bearing sector, with a confidence and an age, shaped like PX4's 72-sector obstacle message. The simulator's true depth feeds it first, as the plan already says, with added delay, noise and gaps; the brake, step-aside and path layers are then tested without any vision method.
2. **Score the cues that need no training first** (B, and the ground-plane range part of A) on the under-canopy renders with exact depth that checkpoint 4 already plans. Their cost is mostly Pi timing.
3. **Only then train a trunk detector or small network** (A, C, D), and expect a real-world drop; the sources give no way to avoid it other than real scoring.
4. **Run the carried walk and soft-obstacle flights** the plan already has as the real score. Those need the camera and the owner, so they are hardware items.

## The interface, the no-training cues and the scoring, in detail (inference)

**The interface.** One report that every producer fills and the brake logic reads: for each bearing sector across the camera's 66 degree view (5 degrees gives about 13 sectors), the nearest distance in metres or "unknown", a confidence, and the age of the reading, with a timestamp and a source label. PX4's own obstacle message has the same shape (72 sectors of 5 degrees). Rules: unknown is never treated as clear (MonoNav's phantom and missing obstacles came partly from treating unseen space as free; PX4's collision prevention blocks directions with no data by default); a stale reading counts as unknown; stop when a sector near the direction of travel is inside the stopping distance for a few frames in a row. Thresholds are proposed and tuned in simulation.
- **Where it sits in the node:** `control/controller.hpp` turns the picture error into a yaw rate and forward speed (`Command`). A brake stage between that output and `link/px4_link.cpp` would cap the forward speed from the obstacle report. Producers sit beside the detector and tracker under `vision/`. The node already has the two patterns needed for a first producer: `vision/truth_source.hpp` receives Gazebo's true figure boxes over UDP from `tools/truth_bridge.py` and matches them to frames by capture time, and `vision/sim_noise.hpp` adds simulated camera noise. A truth-depth producer (Gazebo's depth-camera drone, or rays cast against the trunk cylinders) with injected delay, noise and gaps follows both.
- **Why swappable:** no method is yet known to work, so the brake logic is proven once against truth with faults, then each real producer is scored on the same footing.

**The no-training cues** use classical image processing, with no neural network, so they need no training data and no new data version, and they set the baseline any later network must beat.
- *Looming:* track many small patches between frames (Lucas-Kanade). Things being approached spread outward from a centre point, and the rate of spreading gives the time-to-contact (seconds, not metres; distance is speed times time-to-contact). Weak straight ahead; the drone's own turning has to be subtracted using the gyro (inference).
- *Ground-plane range:* for something standing on the ground, the lower its base appears the closer it is; with the camera height and tilt known, trigonometry gives the ground distance. The node already does this for the person's feet. To measure the geometry alone, score it first with the renders' exact trunk outlines, so the error is the distance method's and not the trunk finding's.

**The scoring** uses the planned under-canopy renders, which **do not exist yet**: today's renders are 3 to 8 m up and 5 to 15 m away. Under-canopy stills at 2 to 3 m with exact depth and trunk outlines are a planned new data version; by the project's rule that needs the owner's agreement and a written "proposed improvements" entry before rendering beyond a smoke test. Each cue would be scored on the plan's gate (every trunk 10 cm or wider in the path reported by 4 m at 3 updates a second or more), misses by trunk width, false stops, distance error against range, and time on the Pi. The Gazebo worlds draw trunks as plain cylinders and the renders may not show twigs, so the real check is the carried walk and soft obstacles in the field. **The interface and the truth-depth tests need no renders and no camera and can start first.**

## The residual risk: thin branches

Because no vision method is shown to see twigs, the plan's other safeguards carry that risk: the 0.5 m/s cap, a route planned through the surveyed gaps (it is no longer taught by carrying the drone: the owner, 2026-12-10), the edge-and-clearings fallback, the owner's prop guards (decided 2026-12-09), and the radio's mode switch. The stopping arithmetic above also shows the cap, not the vision range, is the main safety lever.

## Optional: PX4's own help for the pilot

PX4's collision prevention could limit the pilot's stick in Position mode if the node supplied obstacle distances, but the docs call that path untested and it needs the position estimate. Not needed for the node's own flights.

## Not found

A Pi 4 timing for dense optical flow or any trunk network; any measured ranging error for trunks from drone height; a miss rate for thin obstacles with a single camera; validated persistence or threshold values for vision braking.

## History

- 2026-12-10: page made from the research session on boundary-only GPS and monocular obstacle sensing.
