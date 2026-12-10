---
title: >-
  Finding 46: On the Pi, a 192 px classifier costs about 10 ms more per tracked person than 128 px
category: projects
tags: [drone, finding, audit]
node: finding
id: 46
number: 46
status: recorded
when: 21:53-21:54, `tools/pi_bench/bench_classifier.py`, ultralytics NCNN in Python
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  On the Pi, a 192 px classifier costs about 10 ms more per tracked person than 128 px
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 46: On the Pi, a 192 px classifier costs about 10 ms more per tracked person than 128 px

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**On the Pi, a 192 px classifier costs about 10 ms more per tracked person than 128 px** (21:53-21:54, `tools/pi_bench/bench_classifier.py`, ultralytics NCNN in Python): 14.4 ms against 24.3 ms per crop (median of 600 calls each; p95 15.6 and 25.9 ms), 1,500 MHz, not throttled. Saved: `tools/audit/results/2026-12-08/pi_classifier_timing.json`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 46 | Classifier time per crop on the Pi | 14.4 ms at 128 px, 24.3 ms at 192 px (medians of 600) | 21:53-21:54 | `pi_classifier_timing.json` | the Stage 0 speed gate |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
