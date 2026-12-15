---
title: >-
  S19: Establish matched Gazebo baselines with camera-aware scoring
category: projects
tags: [drone, problem, simulator]
node: problem
id: S19
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T03:23:47Z
updated: 2026-12-13T04:06:27Z
summary: >-
  Establish matched Gazebo baselines with camera-aware scoring
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S19: Establish matched Gazebo baselines with camera-aware scoring

## Problem and evidence

R032 reproduced historical visibility with the legacy scorer's fixed image size. New attempts can use a landscape or portrait camera. That difference changes the meaning of a central-frame or edge-cut test. The smoke course in S18 exercises the tooling but is too short to establish a baseline for the flight behavior.

## Fix

Start with G2 in [[projects/drone/plan/gazebo-simulation-execution|the Gazebo plan]]. Read width, height, vehicle, actor and target height from the attempt manifest and flight profile. Preserve legacy scores alongside the new, explicitly named metrics. Then use the isolated runner for paired normal and crossing baselines, logging camera and timing data. Keep readiness, framing, follow state and actual geometry separate.

## Test and pass mark

Score projected sample boxes in both image sizes, including the same normalized box at either resolution, an edge cut, and missing truth. Run the existing course fixture suite. Capture one baseline per course successfully before running the matched seed series. Archive failed starts and lost-tracking intervals alongside completed runs. Report visibility in the complete window and any restricted window with explicit denominators.

## History

- 2026-12-12 — All five seed pairs scored with matched provenance apart from the intended course inputs. Normal finished 5/5 and crossing finished 3/5. R034 records the baseline and links the loss traces.

- 2026-12-12 — [[projects/drone/rounds/R034-score-framing-with-the-captured-camera-and|R034]] added the camera-aware metrics and scored both courses at seed 11. The other matched seeds are in progress.

- 2026-12-12 — Opened for the camera-aware scoring and baseline work following S18.
