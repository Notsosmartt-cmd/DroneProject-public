---
title: >-
  R035: Compare the as-built camera with the matched landscape baseline
category: projects
tags: [drone, round, simulator]
node: round
id: R035
seq: 35
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R034-score-framing-with-the-captured-camera-and]]"
next: "[[projects/drone/rounds/R036-verify-fixed-camera-visibility-controls-against-gazebo]]"
sources:
  - "conversation"
created: 2026-12-13T04:06:41Z
updated: 2026-12-13T04:33:39Z
summary: >-
  Compare the as-built camera with the matched landscape baseline
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R035: Compare the as-built camera with the matched landscape baseline

## What changes and why

Run the same two Gazebo courses and seeds 11–15 with the as-built upright camera profile. The dimensions, field of view and tilt change together. This is a camera-package comparison against the landscape baseline, using the same sensor baseline and node build.

## How it is judged

Verify that only the camera profile and its SDF inputs differ within each paired attempt. Compare capture outcome, time to engagement, course completion, full-window and 12–18 s denominators, losses and truth separation. This is deterministic screening of five seeds per course. It does not validate raw sensor roll, new detector timing or physics on the real aircraft.

## What ran

The guarded series was started with `tools/sim_lab/baselines.py --camera asbuilt` and the same `shirt_node_places17` binary as the landscape control. The first simulator log identifies the 960 × 1280 camera and 22° tilt. The node launch header shows matching image dimensions, signed tilt and focal length. The paired comparator recognized only the expected camera differences on the first launched case.

`tools/sim_lab/test_camera_pairs.py` passed the camera provenance, projection and timestamp checks.

The comparator now has a `--require-seeds` gate for final reports. Its third test checks that unfinished and unplanned pairs are flagged while scored course failures stay in the report. The live-series report exited 1 with both seed 15 cases listed while those captures were pending.

## Results

Seed 11 normal finished with both profiles. The portrait setup fully framed a bridge-visible target in 1,388/1,513 frames (91.7%). The matched landscape setup recorded 1,383/1,678 (82.4%). The number of received frames differed. These are per-run proportions for one pair. Both manifests matched apart from the intended camera change.

Seed 11 crossing reached the 60 s stop in portrait and ended on target loss in landscape. Portrait recovered after all three logged interruptions (4.20, 4.25 and 4.30 s). It fully framed a bridge-visible target in 1,122/1,555 frames, compared with 732/1,208 before the earlier landscape termination. These whole-window ratios cover different durations. The minimum horizontal separation in the portrait run was 0.03 m, which is not a clearance result. The paired provenance check found only the expected camera changes.

Seed 12 repeated the outcome. Normal finished in both profiles, fully framing a bridge-visible target in 1,459/1,592 portrait frames and 1,364/1,635 landscape frames. Crossing finished with portrait and stopped on target loss with landscape. The counts up to each run's end were 1,160/1,593 and 687/1,176. Portrait recovered after its three interruptions (4.10, 4.20 and 4.30 s). No unexpected camera-pair provenance differences were found.

Seed 13 finished both courses on both profiles, again with only the intended camera changes. The crossing fully framed a visible target in 1,192/1,648 portrait frames versus 1,137/1,699 landscape frames.

Seeds 14 and 15 finished both courses on both profiles. The final ten-pair report passed the completeness and camera-only provenance checks. Normal finished 5/5 for each profile. Crossing finished 5/5 in portrait and 3/5 in landscape. The portrait crossings recovered from all 15 interruptions, which lasted 3.70–4.40 s. See [[projects/drone/findings/finding-174-the-portrait-camera-finished-five-matched|174]] for the full and restricted frame denominators, start times and geometric limits.

## Call

Adopt the as-built portrait profile as the matched reference for this simulator visibility suite. Keep the landscape captures for regression. The full-window crossing score improves partly because two landscape runs ended early. In the 12–18 s window, crossing framing was comparable and slightly lower in portrait. The five-seed screen jointly changes dimensions, field of view and tilt. Collision clearance, the raw sensor roll and field performance remain outside this comparison.

## Problems touched

[[projects/drone/problems/S20-compare-landscape-and-as-built-camera-profiles|S20]].

## Outputs

Landscape inputs: `sim/flights/s19_baseline_seed11/` and `sim/flights/s19_baseline_seeds12_15/`. Portrait inputs: `sim/flights/s20_asbuilt_seeds11_15/`.

Final results: `sim/flights/s20_full_camera_pairs.json` and `sim/flights/s20_all_crossing_projection.json`.

Seed 11 results: `sim/flights/s20_seed11_camera_pairs.json` and `sim/flights/s20_seed11_crossing_projection.json`.

Two-seed snapshot: `sim/flights/s20_through_seed12.json` and `sim/flights/s20_seed11_12_crossing_projection.json`.

Three-seed snapshot: `sim/flights/s20_through_seed13.json`.

Four-seed snapshot: `sim/flights/s20_through_seed14.json`.
