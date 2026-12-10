---
title: >-
  Finding 60: On the video test version 3.2 holds every back view at 1280 px, as version 3.1 did
category: projects
tags: [drone, finding, audit]
node: finding
id: 60
number: 60
status: recorded
when: 2026-12-09 08:18-09:00
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  On the video test version 3.2 holds every back view at 1280 px, as version 3.1 did
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 60: On the video test version 3.2 holds every back view at 1280 px, as version 3.1 did

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**On the video test version 3.2 holds every back view at 1280 px, as version 3.1 did** (2026-12-09 08:18-09:00; `scoreboard.py video`, stock detector). Per-second rule: all five seeds pass all five marks at 1280 px (back views 100%, no wrong lock); at 416 px every seed fails the back-view mark at the same 28%, the stock detector's misses (finding 44 found the same for version 3.1), and one seed made a 2.3 s wrong lock. The node's per-frame rule: 0 of 10. With the fine-tuned detector at 320 px the back views hold (57). Saved: `results/2026-12-09/video_v32.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 60 | Version 3.2 on the video test, stock detector, five seeds | per-second: 1280 px 5 of 5 all marks, 416 px 0 of 5 (back views 28%, the detector); per-frame: 0 of 10 | 2026-12-09 08:18-09:00 | `results/2026-12-09/video_v32.txt` | pass marks in `docs/VIDEO_TEST_PLAN.md` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
