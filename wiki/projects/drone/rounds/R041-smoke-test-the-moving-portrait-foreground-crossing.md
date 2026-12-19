---
title: >-
  R041: Smoke test the moving portrait foreground crossing
category: projects
tags: [drone, round, simulator]
node: round
id: R041
seq: 41
kind: simulator
status: done
prev: "[[projects/drone/rounds/R040-audit-recorded-moving-camera-look-alike-identity]]"
call: needs data
next: "[[projects/drone/rounds/R042-the-new-torso-classifier-in-the-simulated]]"
sources:
  - "conversation"
created: 2026-12-13T04:54:06Z
updated: 2026-12-19T03:26:28Z
summary: >-
  Smoke test the moving portrait foreground crossing
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R041: Smoke test the moving portrait foreground crossing

## What changes and why

Run the R039 foreground world with the moving portrait camera. Use R035 crossing seed 15 as the control and the same frozen node binary. Only the world addition varies. Start with one pair to verify exposure to the crossover and the trace's ability to attribute observed locks.

## How it is judged

Require a valid matched input manifest, two scored terminal records, and timestamped overlap, lock and recovery evidence. Preserve any ambiguity, unobserved time or failed starts. The smoke pair qualifies the setup for additional seeds.

## What ran

The generated foreground world passed the existing scenario dry-run. Its declared changes are the two world paths and the alternate-print asset. Runtime hashes are populated by the live runner. `heavy_guard.py` queued the first capture and is waiting for the configured 12 GB memory headroom. The live score is pending.

## Results

None. The first capture was queued on 2026-12-12 to wait for 12 GB of free memory and never started; the session ended. On 2026-12-15 both lanes of `tools/heavy_guard.py` are free and no flight folder exists beyond the dry run (`sim/flights/s26_foreground_seed15_plan/`).

## Call

Needs data. Closed on 2026-12-15 so that later rounds can open; the smoke pair is still owed under S26.

## Problems touched

[[projects/drone/problems/S26-reproduce-moving-camera-foreground-crossing-on-the|S26]].

## Outputs

Control in `sim/flights/s20_asbuilt_seeds11_15/crossing_15/`. Candidate and run log in `sim/flights/s26_foreground_seed15/`.

## Later

- 2026-12-17: the pair was flown at last; the overlap is verified and the lock stayed on the wearer (S26, history).
