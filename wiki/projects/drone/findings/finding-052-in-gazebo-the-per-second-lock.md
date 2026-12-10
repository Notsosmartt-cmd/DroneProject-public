---
title: >-
  Finding 52: In Gazebo the per-second lock rule follows the wrong person after a tracker swap, so it does not replace the node's rule
category: projects
tags: [drone, finding, audit]
node: finding
id: 52
number: 52
status: recorded
when: 22:53-23:36
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  In Gazebo the per-second lock rule follows the wrong person after a tracker swap, so it does not replace the node's rule
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 52: In Gazebo the per-second lock rule follows the wrong person after a tracker swap, so it does not replace the node's rule

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**In Gazebo the per-second lock rule follows the wrong person after a tracker swap, so it does not replace the node's rule** (22:53-23:36; `tools/audit/gazebo_lock_check.sh`, rule as node overrides, `sim.conf` unchanged). Phase 6 colour set: 7 of 10 passed (the same set under the node's rule, earlier the same day: 10 of 10). Follow set at the Pi's speed: 4 of 5 (node's rule: 5 of 5). Back views held in every run that reached them (31 of 32 back-view spells). Three failures came from one cause: where the target and the crosser overlap, the node's tracker swaps their ids; under the node's rule the wrong follow lasts 0.3-0.7 s before the drop and re-lock, but with the locked track's per-second evidence at the cap of 20 it took 5.1-6.1 s of clear "not target" answers to drop, and the drone followed the crosser that long (`tools/audit/gazebo_lock_review.py` reads each run's tracks against Gazebo's true boxes). A fourth run never locked: the target left the frame 1.6 s after the start, before per-second evidence reached the lock level (first lock about 1.7 s, against 0.3 s). The replay of finding 44 could not show this: the video test's tracker swaps differently. A crossing check (when the locked box separates from another person's, both tracks' evidence goes back to the doubt level) was proposed to the Gazebo session on 2026-12-08; the node's default is unchanged. Saved: `gazebo_lock_per_second.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 52 | Per-second lock rule in Gazebo (phase 6 colour 10 runs, follow 5 runs) | 7 of 10 and 4 of 5 passed (node's rule: 10 of 10, 5 of 5); wrong follow after a tracker swap 5.1-6.1 s in 3 runs (node's rule: 0.3-0.7 s) | 22:53-23:36 | `gazebo_lock_per_second.txt` | `docs/SIM_PLAN.md` phase 6 and 8A pass marks |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
