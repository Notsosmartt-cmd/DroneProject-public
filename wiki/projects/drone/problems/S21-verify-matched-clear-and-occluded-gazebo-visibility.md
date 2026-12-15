---
title: >-
  S21: Verify matched clear and occluded Gazebo visibility fixtures
category: projects
tags: [drone, problem, simulator]
node: problem
id: S21
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T04:14:36Z
updated: 2026-12-13T04:39:43Z
summary: >-
  Verify matched clear and occluded Gazebo visibility fixtures
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S21: Verify matched clear and occluded Gazebo visibility fixtures

## Problem and evidence

R034 separates an actor outside the camera from an apparent detection failure. The visibility suite also needs deliberate obstructions that leave the target inside the camera, plus an absent-target control. This covers the rail and post comparisons prepared in [[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify|R031]].

## Fix

`tools/sim_lab/occlusion_fixtures.py` builds clear, rail, post and absent worlds from one scripted crossing path and fixes the camera at one as-built pose. Use the manifest to render these scenes through the existing Gazebo figure-view entry point in the next visibility round. Compare actual camera frames against timestamped torso obstruction and body-cover proxy. Keep the detector and crop settings fixed across scenes.

## Test and pass mark

All four files passed `gz sdf -k`. A second generation reproduced the manifest, four worlds and four geometry CSVs byte for byte. The offline geometry check verified a clear-to-partial-to-clear rail pass and a clear-to-full-to-clear post pass while the torso is projected in frame, with identical torso projection states in all actor worlds. Across 1,081 planned per-case samples, the clear world has 510 in-view clear samples. Rail produces 401 partial samples. Post produces 313 full and 45 partial samples. There are 1,081 absent observations in the control. The 24-point body grid is a visibility proxy and does not establish rendered clothing visibility.

[[projects/drone/rounds/R036-verify-fixed-camera-visibility-controls-against-gazebo|R036]] verified the matched clear, partial, full and clear-again views against the images. Detector proposals are reported separately, with zero proposals in the absent fixture. [[projects/drone/findings/finding-175-gazebo-visibility-fixtures-reproduce-clear-and|175]] records the cases where limbs remain visible when the body grid or torso proxy says otherwise.

## History

- 2026-12-12 — Prepared the fixture worlds while the portrait baseline series was running. Offline validation shortened the initial rail, which had hidden part of the actor across the entire first in-view segment. The final four worlds and manifest are in `sim/flights/occlusion_fixture_v2/`.
- 2026-12-12 — Added `capture_visibility.py` and `score_visibility.py` under `tools/sim_lab/`. The capture dry-run validated the four fixture hashes, camera profile and WSL arguments. The local scoring test checked time joins, partial and full cover states, separate absent-target detections, the review sheet, and rejection of a changed geometry file. It used generated test images and a stub detector. Live Gazebo frames are still required for the acceptance check.
- 2026-12-12 — [[projects/drone/rounds/R036-verify-fixed-camera-visibility-controls-against-gazebo|R036]] launched the guarded image captures using the reviewed portrait profile.
- 2026-12-12 — R036 verified all four cases and closed the fixture check. The original frame saver discarded about half of one case's sensor frames. The corrected retry saved all 579 delivered frames across the four cases.
