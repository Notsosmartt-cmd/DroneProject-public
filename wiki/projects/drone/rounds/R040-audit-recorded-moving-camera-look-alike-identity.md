---
title: >-
  R040: Audit recorded moving-camera look-alike identity events
category: projects
tags: [drone, round, simulator]
node: round
id: R040
seq: 40
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R039-measure-alternate-print-foreground-cover-with-separate]]"
next: "[[projects/drone/rounds/R041-smoke-test-the-moving-portrait-foreground-crossing]]"
sources:
  - "conversation"
created: 2026-12-13T04:51:42Z
updated: 2026-12-13T04:54:06Z
summary: >-
  Audit recorded moving-camera look-alike identity events
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R040: Audit recorded moving-camera look-alike identity events

## What changes and why

Replay identity scoring on the saved R028 alternate-print Gazebo runs. Use rendered truth boxes from their own moving camera. Expose ambiguous or unobserved lock assignments and gaps separately before using the scorer on any new controller baseline.

## How it is judged

Keep all five attempts. Compare the recorded 41.5 s takeover and subsequent wrong-person interval with the legacy result and the uncertainty-aware trace. Require an exact repeated report on the same logs. Check the effect of the association margin and avoid extrapolating across missing frames.

## What ran

`score_identity.py` reused the legacy track and truth parsers and IoU. It measured recorded intervals in both the full and active scopes. Association requires a seen track, a visible truth box and IoU of at least 0.30. A competing box over the same floor within 0.10 IoU creates an ambiguous association. Intervals over 0.5 s remain unverified. Unit checks covered tie, unobserved track, missing truth and clipped clock gap. The five-run report and its repeat were byte-identical.

## Results

One of the five R028 attempts records a 6.976 s verified wrong-person lock, from 41.510 to 48.486 s. It ends at a documented drop and the legacy run stops on target loss. At the takeover the crosser was well ahead of the target in IoU. Doubling the ambiguity margin preserved the interval. [[projects/drone/findings/finding-179-the-recorded-look-alike-takeover-survives|179]] records the frame evidence and separate unobserved time.

## Call

Adopt the trace as an independent moving-camera baseline scorer. Keep projected-box outputs distinct from mask-derived pixel truth. Preserve the historical score for comparison and give any new controller configuration its own matched run.

## Problems touched

[[projects/drone/problems/S25-reproduce-moving-camera-identity-events-with-ambiguity|S25]].

## Outputs

`sim/flights/s25_r028_identity/`, `sim/flights/s25_r028_identity_repeat/`, `sim/flights/s25_r028_identity_margin20/` and `sim/flights/s25_portrait_single_actor/`.
