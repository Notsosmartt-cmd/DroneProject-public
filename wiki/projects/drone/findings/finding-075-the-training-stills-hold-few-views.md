---
title: >-
  Finding 75: The training stills hold few views from where the drone actually follows
category: projects
tags: [drone, finding, audit]
node: finding
id: 75
number: 75
status: recorded
when: 2026-12-09 16:22
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T08:26:30Z
summary: >-
  The training stills hold few views from where the drone actually follows
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 75: The training stills hold few views from where the drone actually follows

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

*Times corrected 2026-12-10 (problem P2): 16:22 is the output file's own stamp (`flown_vs_rendered.txt`); 18:10 was written earlier by mistake.*

## What was found

**The training stills hold few views from where the drone actually follows** (2026-12-09 16:22; the five Gazebo follow runs of `~/node_logs/lock_pfx_follow_20261209_0035_fixed` against version 3.2 batch `a`'s index; output in `tools/audit/results/2026-12-09/flown_vs_rendered.txt`). In the follow runs the drone held 7.2-11.4 m from the person (5% to 95%, median 9.7 m; the follow law's own range estimate) at 2.5 m height with a level camera, and the person was walking away from it in 66% of tracking frames, so the back is the usual view. Version 3.2's crops: 31% are 7-12 m away, 31% from a camera 4 m up or lower, 9% both; of 877 target crops, 14 are back views from that geometry. The camera grid spreads the stills over 4-28 m and 2-13 m heights for the later checkpoints (patrol and search fly higher), which is right for coverage but leaves the follow's own view thin. One scripted follow world only; the patrol and search checkpoints have no flown distribution yet. Candidate 5 in `docs/DATA_POOLS.md`.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
