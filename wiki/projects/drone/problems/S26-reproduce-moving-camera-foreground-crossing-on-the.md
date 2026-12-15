---
title: >-
  S26: Reproduce moving-camera foreground crossing on the current portrait baseline
category: projects
tags: [drone, problem, simulator]
node: problem
id: S26
area: simulator
status: in-progress
track: software
sources:
  - "conversation"
created: 2026-12-13T04:53:43Z
updated: 2026-12-13T04:54:28Z
summary: >-
  Reproduce moving-camera foreground crossing on the current portrait baseline
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S26: Reproduce moving-camera foreground crossing on the current portrait baseline

## Problem and evidence

The labelled foreground scene from [[projects/drone/rounds/R039-measure-alternate-print-foreground-cover-with-separate|R039]] has a fixed camera. The saved historical takeover from [[projects/drone/rounds/R040-audit-recorded-moving-camera-look-alike-identity|R040]] used a different scenario. The current moving portrait baseline needs its own paired crossing with the foreground actor enabled.

## Fix

Reuse the generated foreground world and R035 crossing input. Keep seed, vehicle, controller binary, profile and model hashes fixed. First verify one pair through the isolated runner and identity scorer. Use the actor-pair trace to check whether the moving camera encounters visible overlap before scaling.

## Test and pass mark

Capture and score matched planned seeds, retain terminal events, and report any clock gaps or ambiguous assignments. Confirm at least one verified moving-camera actor overlap before making an overlap performance claim. Keep a frame trace for each wrong-person interval or loss of lock.

## History

- 2026-12-12 — Opened after R040 to extend the portrait baseline with the foreground world.
- 2026-12-12 — [[projects/drone/rounds/R041-smoke-test-the-moving-portrait-foreground-crossing|R041]] passed scenario validation and queued the first guarded run. Runtime provenance and overlap exposure remain to be checked after capture.
- 2026-12-15: R041's capture never started (queued for memory on 2026-12-12, then the session ended); R041 closed as needs data. The scenario and its dry run are kept; the pair is still to be flown.
