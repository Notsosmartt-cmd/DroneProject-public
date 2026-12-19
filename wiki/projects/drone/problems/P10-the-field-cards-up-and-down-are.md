---
title: >-
  P10: The field card's up and down are the opposite of the owner's, and a missing video sounds like a saved one
category: projects
tags: [drone, problem, records]
node: problem
id: P10
area: records
status: found
track: software
found_in: bench tests 2026-12-19
sources:
  - "conversation"
created: 2026-12-19T20:00:09Z
updated: 2026-12-19T20:00:09Z
summary: >-
  The field card's up and down are the opposite of the owner's, and a missing video sounds like a saved one
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# P10: The field card's up and down are the opposite of the owner's, and a missing video sounds like a saved one

## Problem and evidence

- `tools/one_button/package/FLIGHT_CARD.md` and `BENCH_TESTS.md` say SC up is normal and SC down is Land, SB down is automatic. The owner calls the lever end by the joysticks "up", so in their words SC **up** is Land and SB **up** is automatic ([[references/drone-radio-switch-directions|the switch directions]]). On 2026-12-19 this made SC look reversed.
- The node plays the same two notes for "videos saved" and for "NO VIDEO" (`node/src/main.cpp`, where the recorder's news is announced), so the owner, offline in the field, cannot tell them apart by ear.

## Fix

Rewrite both package files in the owner's words, as in `docs/field-card-2026-12-19.html`, or replace the package's card with it. Give a missing video its own sound. SA and SD are buttons: write "light on" and "light off".

## Test and pass mark

Both files agree with the table of the switch directions, row for row. On the bench, a recording that fails sounds different from one that is saved.

## History

- 2026-12-19: found in the bench tests with the owner ([[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]). Not changed there: the package and the node belonged to another session that day.
