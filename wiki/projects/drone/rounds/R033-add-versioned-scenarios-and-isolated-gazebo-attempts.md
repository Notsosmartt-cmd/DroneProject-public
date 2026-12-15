---
title: >-
  R033: Add versioned scenarios and isolated Gazebo attempts
category: projects
tags: [drone, round, simulator]
node: round
id: R033
seq: 33
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R032-reproduce-gazebo-outcomes-and-audit-truth-joins]]"
next: "[[projects/drone/rounds/R034-score-framing-with-the-captured-camera-and]]"
sources:
  - "conversation"
created: 2026-12-13T03:18:22Z
updated: 2026-12-13T03:26:19Z
summary: >-
  Add versioned scenarios and isolated Gazebo attempts
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R033: Add versioned scenarios and isolated Gazebo attempts

## What changes and why

Add a schema for repeatable Gazebo cases and a runner that owns the processes and output paths it creates. The legacy chain uses shared output paths and process-name cleanup. Reuse the existing PX4, Gazebo, truth and follow tools through explicit paths.

## How it is judged

Validate identities, units, flight profile and asset hashes on existing inputs. Reject reuse of an attempt directory. Reproduce a dry-run match and reject a changed seed. Verify an isolated live crossing capture, host-side scoring, a busy-endpoint refusal and cleanup. Compare two completed captures from the same scenario.

## What ran

`tools/sim_lab/test_scenarios.py` and `tools/audit/test_sim_run_report.py` passed. Live attempts use the existing x500 model, profile camera, crossing course, seed 11 and 20 seconds from engagement. Launched through the Gazebo lane with PX4 on local UDP only.

The first live capture reached the time limit. Its scoring stage failed because WSL system Python lacks NumPy. Host-side scoring recovered the saved evidence. The final workflow captures in WSL and scores using the Windows analysis environment.

## Results

The two final captures had identical comparison provenance and separate Gazebo partitions, PX4 working directories and outputs. Both reached the configured time limit. The scorer measured 16.8 and 16.7 s in tracking after accounting for state transitions, with 400/400 joined active rows each. Horizontal minima were 0.37 and 0.40 m in the respective truth windows. These smoke runs verify capture and scoring. Flight acceptance still requires the matched G2 tests.

While the first final capture was active, a conflicting launch recorded failure with no child processes started. The active attempt completed. After cleanup, no PX4, Gazebo server, truth bridge or truth recorder from the attempts remained. CLI tests also verified directory reuse rejection and changed-seed detection.

## Call

Adopt the isolated baseline runner and host scoring. UDP ports remain exclusive and the runner checks them before launch. The case contract supports the existing x500 baseline profile and as-built camera choices. Sensor perturbations and camera-aware baseline metrics move to later suite work. Legacy launcher behavior remains available through its original entry points.

## Problems touched

[[projects/drone/problems/S18-give-gazebo-runs-versioned-scenarios-and-isolated|S18]].

## Outputs

`tools/sim_lab/README.md` documents the commands. Local evidence is under `sim/flights/s18_live1`, `s18_live2`, `s18_busy` and `s18_live3`. Each directory is unique. Manifest matching excludes the assigned transport partition and timestamps.
