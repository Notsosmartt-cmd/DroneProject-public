---
title: >-
  Finding 137: The node crashed at take-off when PX4's altitude was not a number
category: projects
tags: [drone, finding, audit]
node: finding
id: 137
number: 137
status: recorded
sources:
  - "conversation"
created: 2026-12-12T01:48:21Z
updated: 2026-12-12T01:48:21Z
summary: >-
  The node crashed at take-off when PX4's altitude was not a number
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 137: The node crashed at take-off when PX4's altitude was not a number

*2026-12-11 19:10-20:20, rounds gfn13 and gfn14, problem F9.*

## What was found

In round gfn13 the node crashed at take-off in 5 of 16 flights, in every setting. A crash dump shows the cause: PX4 gives its relative altitude as NaN until it has a home position; the ground-flow height check (`<= 0`) lets NaN through, the solver's points all became NaN, and it read the middle of an empty list. Whether it happened depended on when the first frames came. No earlier saved node log shows a dumped core.

Fixed in three places: the height source, the solver (bad input or a bad step gives no estimate) and the velocity sent to PX4 (never NaN). The new test `ground_flow_solver_survives_bad_input` ends the old test program without its summary line and passes on the fixed one (91 tests, 780 checks). No crash in the 9 flights flown to their end since (rounds gfn14, gfn15).

## Record

- `tools/audit/results/2026-12-10/chain_gfn13/`, `chain_gfn14/`, `chain_gfn15/`; the dump in `%LOCALAPPDATA%/Temp/wsl-crashes/`.

## Leads to

[[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]]. The Pi needs the fixed node before it flies.
