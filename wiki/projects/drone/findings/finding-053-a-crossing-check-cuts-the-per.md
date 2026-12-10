---
title: >-
  Finding 53: A crossing check cuts the per-second rule's wrong follows from 5-6 s to 1.3-1.8 s, still not enough to beat the node's rule
category: projects
tags: [drone, finding, audit]
node: finding
id: 53
number: 53
status: recorded
when: 2026-12-08 23:48 to 2026-12-09 01:20
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  A crossing check cuts the per-second rule's wrong follows from 5-6 s to 1.3-1.8 s, still not enough to beat the node's rule
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 53: A crossing check cuts the per-second rule's wrong follows from 5-6 s to 1.3-1.8 s, still not enough to beat the node's rule

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**A crossing check cuts the per-second rule's wrong follows from 5-6 s to 1.3-1.8 s, still not enough to beat the node's rule** (2026-12-08 23:48 to 2026-12-09 01:20). `crossing_doubt` (node config, off by default; `LockManager::crossing` and `VisionPipeline::check_crossing`): when the locked box has overlapped another track's box (IoU 0.1) and comes apart (IoU 0.02), the locked score goes down to the doubt level and the other's up to it. Unit tests 64, checks 649, none failed. Gazebo, phase 6 colour 10 runs / follow 5 runs: per-second with the check 5 of 10 and 5 of 5 (swaps caught, but 1.3-1.8 s on the crosser still counts as a switch; one run never locked at the start, as in 52); the node's rule with the check 10 of 10 and 4 of 5 (the failed follow: 3 s on the crosser after a crossing where the locked track lost its box, so no answers came to drop it; one in five is within chance). The node's rule without the check: 10 of 10 and 5 of 5. The default stays. The first build wrote the crossing event with a comma, which split the CSV row and broke the set's own scoring; the tables come from repaired copies (`tools/audit/fix_crossing_csv.sh`) and the source is fixed. Saved: `gazebo_lock_crossing.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 53 | Crossing check in Gazebo (phase 6 colour 10, follow 5) | per-second + check: 5 of 10, 5 of 5, wrong follow 1.3-1.8 s; node's rule + check: 10 of 10, 4 of 5 | 2026-12-08 23:48 to 2026-12-09 01:20 | `gazebo_lock_crossing.txt` | `docs/SIM_PLAN.md` phase 6 and 8A pass marks |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
