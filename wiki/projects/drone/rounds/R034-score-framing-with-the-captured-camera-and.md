---
title: >-
  R034: Score framing with the captured camera and establish course baselines
category: projects
tags: [drone, round, simulator]
node: round
id: R034
seq: 34
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R033-add-versioned-scenarios-and-isolated-gazebo-attempts]]"
next: "[[projects/drone/rounds/R035-compare-the-as-built-camera-with-the]]"
sources:
  - "conversation"
created: 2026-12-13T03:26:19Z
updated: 2026-12-13T04:06:41Z
summary: >-
  Score framing with the captured camera and establish course baselines
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R034: Score framing with the captured camera and establish course baselines

## What changes and why

Add independent camera-aware counts alongside the historical portrait scorer. Use the camera dimensions and target height recorded with the attempt. Compare the existing normal and crossing worlds at the same seed, model, camera, rung and duration.

## How it is judged

Test equivalent normalized boxes on both camera sizes, frame-edge cuts, missing truth, a never-tracking attempt and explicit full and restricted denominators. Run the previous saved-attempt fixtures. Capture and score seed 11 in both worlds before starting seeds 12–15. Expect only scenario and world-specific asset differences within each seed pair.

## What ran

The camera metric tests, saved-run fixtures and scenario tests passed. Run the series with `tools/sim_lab/baselines.py` in the Gazebo lane, and compare it with `tools/sim_lab/report_baselines.py`.

## Results

Seed 11 captured and scored on both courses. Only expected world, scenario name and additional red-actor assets differed between the two manifests. The normal course took 88.39 s from node start to first tracking and finished its 60 s window. The crossing course started tracking at 22.27 s, recovered twice after holding, then stopped after a third loss lasting 6 s. Inspect the state timeline rather than treating a complete capture as a completed follow.

| Seed 11 | Full follow frames | Projected truth | Fully framed and visible | Locked and seen | 12–18 s locked and seen | Horizontal truth minimum |
|---|---:|---:|---:|---:|---:|---:|
| Normal | 1,678 | 1,678 | 1,383 | 1,661 | 157/157 | 1.97 m |
| Crossing | 1,208 | 1,063 | 732 | 779 | 130/155 | 0.07 m |

Missing projection is tracked separately, including occasions when the target might be behind the camera. The minimum horizontal separation does not measure three-dimensional clearance. The crossing overhead reference-point proxy was 1.69 m and is not a collision calculation. Both logged a median receive interval of 0.033 s.

All five seed pairs captured and scored. Across seeds 11–15 the normal course completed 5/5 and the crossing course 3/5. There were no unexpected provenance changes within a pair or across seeds. Within each pair the scene and its additional red actor assets differ by design. The capture window was 60 seconds from engagement.

Seed 12 repeated both outcomes. Normal received 1,635 follow frames, with all projected and 1,364 fully framed and visible. Crossing received 1,176 frames, with 148 missing projections and 687 fully framed and visible. The two-seed comparison found no unexpected provenance changes.

`tools/sim_lab/loss_trace.py` built event-window traces for both crossing captures. Each had two recoveries and a terminal 6.05 s control-state interval. The terminal interval contained zero target-visible or locked-and-seen samples in either run. Of 175 and 181 received frames, 116 and 117 had no projected target entry. The bridge can omit targets that have no projection, so missing entries alone do not demonstrate a dropped truth stream. Any detected boxes in these windows cannot be assumed to belong to the target.

## Call

Adopt the scoring and the landscape course baseline. Run the same series with the as-built portrait camera geometry before attributing the two failures to a controller regression. Historical cross5 used a different optics and timing setup. The first camera comparison keeps the node build, sensor baseline, courses and seeds fixed. The component changes in the as-built profile need separate tests to isolate their effects.

## Problems touched

[[projects/drone/problems/S19-establish-matched-gazebo-baselines-with-camera-aware|S19]].

## Outputs

The seed 11 work directory is `sim/flights/s19_baseline_seed11/` and its paired report is `sim/flights/s19_seed11_report.json`. Its manifest and attempt records store capture inputs and lifecycle. `score.json` preserves the old scorer fields and adds camera and frame-window metrics.

The partial two-seed comparison and loss trace are `sim/flights/s19_through_seed12.json` and `sim/flights/s19_seed11_12_loss_trace.json`.

Follow-up pose reconstruction joined all 175 and 181 terminal samples to a simulator pose within about 35 ms of capture. The torso was behind or inside the near clipping plane in 71 and 72 frames, outside both image axes in 69 and 70, and outside the vertical axis in 35 and 39. Neither window had a torso projection inside the frame. This is a geometric test without occlusion, using the captured camera and scripted actor pose. It differs from the bridge's full-body box and is not a pixel-level visibility check.

The full five-seed comparison and crossing loss traces are `sim/flights/s19_full_report.json` and `sim/flights/s19_crossing_loss_trace.json`. Capture and scoring exited successfully for all ten attempts. Course outcomes are recorded separately.

`tools/sim_lab/loss_projection.py` generated `sim/flights/s19_crossing_loss_projection.json` from the five crossing attempts.
