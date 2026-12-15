---
title: >-
  Finding 167: The version 3.5 scoreboard used 155 validation targets from val1
category: projects
tags: [drone, finding, audit]
node: finding
id: 167
number: 167
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T03:03:36Z
updated: 2026-12-13T03:03:36Z
summary: >-
  The version 3.5 scoreboard used 155 validation targets from val1
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 167: The version 3.5 scoreboard used 155 validation targets from val1

## What was found

December 12 recount. The v3.5 pilot's internal validation split contains 14 target JPEGs. Its 192 px scoreboard used the separate val1 batch, which contains 155. The 14 in the pilot narrative and [[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|106]] describes the wrong split for this run. This corrects the sample count only. No scores were recomputed.

## Record

Under `sim/shirt_render/`, count `*.jpg` in `synthetic_data/v3.5_2026-12-09_near_follow_bundle/batches/{pilot1,val1}/crops/val/target/`. Confirm against `recipes/cls_v3.5_pilot1.json`, `runs/cls_v3.5_pilot1/view.json` and `runs/audit/scoreboard/cls_v3.5_pilot1_192/entry.json` (val_crops). `tools/audit/scoreboard.py` reads validation target and not_target directories there for threshold selection.

## Leads to

[[projects/drone/plan/synthetic-quality-execution|Synthetic data handoff]]. The proposed 60-target minimum was already exceeded. Measure validation diversity and threshold stability before funding more validation renders.
