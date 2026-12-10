---
title: >-
  Finding 59: At 192 px version 3.2 is better than at 128 px on nearly every measure
category: projects
tags: [drone, finding, audit]
node: finding
id: 59
number: 59
status: recorded
when: 2026-12-09 08:31-08:50
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  At 192 px version 3.2 is better than at 128 px on nearly every measure
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 59: At 192 px version 3.2 is better than at 128 px on nearly every measure

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**At 192 px version 3.2 is better than at 128 px on nearly every measure** (2026-12-09 08:31-08:50; five seeds each). On version 3.2's test: targets found 88.2% against 84.2%, target sides accepted 89.7% against 85.8%, wrong accepts 6.2% against 7.1%, the other-print look-alike 9.8% against 16.7%, navy 5.9% against 8.0%; on version 3.1's test wrong accepts 2.5% against 3.5% (the limit is 2%). The plain same cloth: 11.2% against 12.2%, with a seed spread of 0.8-17.9%, which follows the threshold picked on 48 validation targets (0.01-0.28). A validation split of a few hundred targets from runs of their own (roadmap step 12; version 3.3 batch `val`) is what that spread waits on. On the Pi a crop takes 24 ms at 192 px against 14 ms at 128 px (46). Saved: `results/2026-12-09/scoreboard_v32_192.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 59 | Version 3.2 at 192 px against 128 px, five seeds | targets found 88.2 against 84.2%, wrong accepts 6.2 against 7.1% (v3.1 test 2.5 against 3.5%), plain same cloth 11.2% (0.8-17.9%) | 2026-12-09 08:31-08:50 | `results/2026-12-09/scoreboard_v32_192.txt` | step 3's exit; spec point 8 |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
