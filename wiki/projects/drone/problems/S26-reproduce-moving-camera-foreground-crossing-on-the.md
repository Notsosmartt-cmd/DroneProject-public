---
title: >-
  S26: Reproduce moving-camera foreground crossing on the current portrait baseline
category: projects
tags: [drone, problem, simulator]
node: problem
id: S26
area: simulator
status: done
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
- 2026-12-17, 02:28 to 02:56: **the pair flown** (seed 15, camera as mounted, build first20, the camera noise on; `tools/sim_lab/scenarios/s26_{control,foreground}_seed15.json`, results in `sim/flights/s26_*_seed15_first20/`, identity in `identity.json/summary.json` and `frames.csv`). Both ran the full 60 s. **Overlap verified:** in the foreground flight the second person was in the picture with the wearer in 235 of 1,373 active frames, covering up to 75% of them (54 frames over 5%), their boxes overlapping up to IoU 0.22 (102 frames); in the control they never came into the picture. **Identity held:** no time on the wrong person in either flight. Active 60 s: control 58.96 s on the wearer, 1.04 s unmatched; foreground 57.69 s on the wearer, 1.45 s unmatched, 0.87 s holding the lock while the wearer was covered. Nearest over the ground 1.34 m (control), 1.45 m (foreground). A second pair (seed 16) is queued to finish the test ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
- 2026-12-17, 06:08: **seed 16 the same, closed.** Control: 58.59 s on the wearer, 1.41 s unmatched, nobody else in the picture. Foreground: the second person in the picture with the wearer in 310 frames, covering up to 83%, boxes overlapping up to IoU 0.25; 54.13 s on the wearer, 3.01 s unmatched, 2.82 s holding the lock while they were covered, **no time on the wrong person**. Nearest over the ground 1.26 and 1.28 m. `sim/flights/s26_*_seed16_first20/` ([[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]]).
