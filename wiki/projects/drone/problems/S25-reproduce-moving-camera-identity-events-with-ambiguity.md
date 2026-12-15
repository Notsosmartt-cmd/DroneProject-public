---
title: >-
  S25: Reproduce moving-camera identity events with ambiguity and gap accounting
category: projects
tags: [drone, problem, simulator]
node: problem
id: S25
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T04:51:41Z
updated: 2026-12-13T04:53:43Z
summary: >-
  Reproduce moving-camera identity events with ambiguity and gap accounting
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S25: Reproduce moving-camera identity events with ambiguity and gap accounting

## Problem and evidence

The fixed-camera alternate-print case has pixel truth. The saved moving-camera runs record actor boxes and track boxes with independent timing. Their legacy score assigns the best box even when the runner-up is close or the tracker has not seen the track on the frame.

## Fix

Re-score the recorded R028 crossing set with an explicit IoU margin, observed-track check, and separate treatment of missing truth and gaps. Preserve the legacy measured event as an independent baseline.

## Test and pass mark

Reconcile all five attempts including the terminal loss. Verify the previously recorded takeover with the frame and event timestamps and quantify ambiguous and unverified time. Test association ties, unseen tracks and a recording gap. Keep the two scoring methods available for comparison.

## History

- 2026-12-12 — Started [[projects/drone/rounds/R040-audit-recorded-moving-camera-look-alike-identity|R040]] from the retained R028 logs.
- 2026-12-12 — R040 verified the takeover in all five retained attempts' comparison, with one sustained event and four other active windows without verified wrong-person time. Accepted the repeatable frame trace for simulator baselines.
