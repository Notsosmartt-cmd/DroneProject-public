---
title: >-
  Finding 169: Saved classifier recipes match their split counts and have no exact cross-split crop duplicates
category: projects
tags: [drone, finding, audit]
node: finding
id: 169
number: 169
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T03:31:15Z
updated: 2026-12-13T03:31:15Z
summary: >-
  Saved classifier recipes match their split counts and have no exact cross-split crop duplicates
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 169: Saved classifier recipes match their split counts and have no exact cross-split crop duplicates

## What was found

Source listings and class counts matched the saved base classifier recipe views. No scene or sky reserved for testing appeared in train or validation. No identical image bytes or still keys crossed roles within the three audited recipes.

| Recipe | Train / validation / test crops | Train–validation / train–test / validation–test hash candidates |
|---|---:|---:|
| cls_v3.2_a | 2,600 / 270 / 1,315 | 5 / 12 / 5 |
| cls_v3.3_pilot1 | 957 / 121 / 443 | 1 / 4 / 0 |
| cls_v3.5_pilot1 | 1,158 / 1,549 / 409 | 4 / 1 / 1 |

Each candidate count is the number of images in the right-hand role with at least one match on the left. The search used the project's 256-bit difference hash and its 10-bit threshold. The closest training pair for each of the 17 flagged test crops was inspected. Similar silhouettes, blur, haze and crop padding account for candidates with visibly different clothing, poses or backgrounds. This check flags patterns worth reviewing and does not prove rendered image identity. The remaining alternative matches and validation candidates were not visually rechecked.

## Record

`tools/audit/recipe_split_audit.py` reads `runs/<recipe>/view.json` and reconstructs the unfiltered source roles through `pools.py`. It compares registered inputs, not generated augmentations or oversampled training links. Runs on the three base recipe views completed with exit 0. Local JSON with candidate crop paths and the contact sheet are under `sources/downloads/real_coverage_r031/recipe_split_audit.json` and `split_near_match_review.jpg`. No recipe, split or class changes were made.

## Leads to

[[projects/drone/plan/synthetic-quality-execution|Synthetic data improvement plan]], [[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify|R031]], and [[projects/drone/findings/finding-167-the-version-3-5-scoreboard-used-155|167]]. Use the same provenance check on the next approved pilot.
