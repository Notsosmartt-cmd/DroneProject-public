---
title: >-
  R036: Verify fixed-camera visibility controls against Gazebo images
category: projects
tags: [drone, round, simulator]
node: round
id: R036
seq: 36
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R035-compare-the-as-built-camera-with-the]]"
next: "[[projects/drone/rounds/R037-probe-timestamped-gazebo-segmentation-on-animated-actors]]"
sources:
  - "conversation"
created: 2026-12-13T04:33:39Z
updated: 2026-12-13T04:41:10Z
summary: >-
  Verify fixed-camera visibility controls against Gazebo images
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R036: Verify fixed-camera visibility controls against Gazebo images

## What changes and why

Hold the as-built upright portrait camera and scripted crossing path fixed. Capture the clear, rail and post worlds with the actor, plus an absent-world control. Use the resulting images to check the body grid's obstruction states.

## How it is judged

Check hashes, camera pose, dimensions and captured simulation timestamps for all cases. Inspect matched images around clear, partial and full cover and verify that the actor reappears inside the frame. Record image and proxy disagreements with times. Show the raw person proposals in each condition, including the absent control. Identity, tracking recovery and vehicle dynamics are outside this fixed-camera test.

## What ran

The first clear-scene attempt received 145 Gazebo frames but saved only 73. The timestamp guard in `tools/figure_view.py` rejected sensor intervals slightly below the nominal quarter second on the 4 ms physics clock. Keep only the client-side rate limit for requests below the sensor's 1 Hz floor. Preserve the failed attempt in `sim/flights/s21_visibility_capture/` and rerun all four scenes under `sim/flights/s21_visibility_capture_v2/`.

## Results

The retry saved 144, 145, 145 and 145 frames for clear, rail, post and absent. Every image decoded at 960 × 1280 and joined to the fixture clock within 14.7 ms. All four completed on the guarded Gazebo lane, and the guarded YOLO11n audit exited successfully. The `test_visibility_score.py` fixture test passed.

The central crossing matched the planned order in the images. At 22.252 s the clear actor was visible, the rail hid part of the torso, the post hid the actor's body and the absent scene held no actor. At 22.500 s the post showed an exposed hand and shoe despite 100% body-grid cover. The torso-outside proxy also excluded visible limbs at image boundaries. The absent control received zero proposals. [[projects/drone/findings/finding-175-gazebo-visibility-fixtures-reproduce-clear-and|175]] records the per-state denominators and examples.

## Call

Adopt the clear, rail, post and absent fixtures for repeated timing and visibility checks. Use pixel review or visible masks for assertions about every limb or garment marking. Use a separate moving-camera test to measure identity recovery.

Move [[projects/drone/problems/S22-verify-animated-actor-pixels-at-occlusion-boundaries|S22]] to Ready. The rendered limb discrepancies need pixel-level verification before adding more complex occluders.

## Problems touched

[[projects/drone/problems/S21-verify-matched-clear-and-occluded-gazebo-visibility|S21]].

## Outputs

Inputs in `sim/flights/occlusion_fixture_v2/`. Initial attempt in `sim/flights/s21_visibility_capture/`. Retry ledger, frames and renderer logs in `sim/flights/s21_visibility_capture_v2/`.

Inspection and scoring outputs in `sim/flights/s21_visibility_score/`. The transition sheet samples the shared second crossing. The boundary sheet shows the three documented proxy discrepancies with proposal boxes.
