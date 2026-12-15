---
title: >-
  Finding 115: Version 3's renders deleted to save space
category: projects
tags: [drone, finding, audit]
node: finding
id: 115
number: 115
status: recorded
sources:
  - "conversation"
created: 2026-12-11T03:20:39Z
updated: 2026-12-11T03:20:39Z
summary: >-
  Version 3's renders deleted to save space
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 115: Version 3's renders deleted to save space

*2026-12-10 20:45, at the owner's request.*

## What was found

Version 3 (`sim/shirt_render/synthetic_data/v3_2026-12-04_evidence_labels`) was rendered with the identification-pass material fault found on 2026-12-04: after a person's first identification pass every face of the shirt used the front panel, so the heart print showed on backs and sleeves, the trousers rendered wrong, and the pass counted print on backs, so back-view labels were wrong ([[references/drone-render-idpass-material-bug]]). It was withdrawn that day, superseded by version 3.1, and registered as allowed for nothing. Nothing trained or tested since then used it.

Deleted: every still, identification image, crop, detector set and preview of batches `a` and `calib`, 4.2 GB on disk (the 8.2 GB read earlier that evening counted files the registry's path walk reached twice). Kept in the folder (53 MB): `MANIFEST.md` with a deletion note at the top, `pool.json`, each batch's `batch.json`, `prepare_summary.json` and logs, and 21 example stills (three per place from batch `a`) with their `meta.json` in `examples/`, as the record of the fault. The registry (`sim/shirt_render/data_pools.json`) marks it deleted. The recipes `cls_v3_a`, `cls_v3_a_2class` and `det_v3_a` can no longer be built; the models trained from it stay in `sim/shirt_render/runs/`.

## Record

- Sizes read with `du` before and after; the folder was git-ignored apart from its MANIFEST, `pool.json` and `batch.json` files, which are kept.

## Leads to

Nothing open. Version 3.1 and later carry the fix (`env_common.id_pass`).
