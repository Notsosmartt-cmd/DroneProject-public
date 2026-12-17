---
title: >-
  Finding 228: Rendered crops are told from real ones 93 to 98 percent of the time, and the drone camera's look costs 5 to 12 points
category: projects
tags: [drone, finding, audit]
node: finding
id: 228
number: 228
status: recorded
sources:
  - "conversation"
created: 2026-12-17T07:27:35Z
updated: 2026-12-17T07:27:35Z
summary: >-
  Rendered crops are told from real ones 93 to 98 percent of the time, and the drone camera's look costs 5 to 12 points
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 228: Rendered crops are told from real ones 93 to 98 percent of the time, and the drone camera's look costs 5 to 12 points

## What was found

*2026-12-17, 02:12 to 02:28, while step 1 of [[projects/drone/plan/training-tests|the training tests]] trained. Two measures written for tests T8 and T9; nothing trained for them. Real crops read, not copied; their camera-look copies are in `sim/shirt_render/runs/audit/look_tests/` (git-ignored).*

**1. How far rendered crops of the wearer are from the real ones** (`tools/audit/render_gap.py`): 256 numbers per crop from the general pretrained classifier, then the distance between the two clouds and how often a crop's five nearest neighbours mostly come from its own side (50% = cannot be told apart).

| Against the real crops of the wearer | All sizes: distance, told apart | 150 to 400 px only |
|---|---|---|
| real, another draw (the floor) | 0.06, 52% | 0.09, 49% |
| rendered 3.2 | 1.06, 98% | 1.30, 93% |
| rendered 3.6 | 0.86, 96% | 1.14, 94% |
| 3.2, cloth brightened to the real range (T7) | 1.05, 98% | 1.27, 94% |
| 3.2, a third darkened (T7) | 1.07, 98% | 1.31, 93% |
| 3.2, camera look on half (T8) | 1.26, 97% | 1.42, 94% |

- Rendered crops are told from real ones nearly always, at every size. Version 3.6 is a little nearer than 3.2, as its cloth moved half way.
- Brightening the cloth to the real range hardly moves the number: most of the gap is something else in the picture (the phone's pictures are three times as sharp, finding 224). ^[inferred]
- The camera look moves the renders away from the phone's pictures, as it should: it softens them towards the drone's camera, which the phone is not. This measure cannot judge T8; it can judge T7 and future render changes.

**2. The tests through the drone camera's look** (`tools/audit/score_through_look.py`; version 3.2's stills, five runs, wearer found at 2% of others):

| Test | As it is | Through the look |
|---|---|---|
| v3.1 test | 89.0% | 83.9% |
| v3.2 test | 83.7% | 71.4% |
| v3.3 pilot test | 77.1% | 64.8% |
| real photos 2026-12-12 | 61.2% | 60.7% |

Today's training loses 5 to 12 points on rendered pictures made to look as the drone's camera does. The real photos lose almost nothing: a phone's picture softened is still more detailed than a render ^[inferred]. T8 trains half the pictures through the look and is judged on this table.

## What this does not show

- Whether T7 helps the model: that is training, not this measure.
- The drone's own camera on real people: no such pictures are labelled.

## Record

`tools/audit/results/2026-12-17/render_gap_all.txt`, `render_gap_150_400.txt`; the look scores printed by `tools/audit/score_through_look.py cls_p_base_192`.

## Leads to

[[projects/drone/plan/training-tests|the training tests]], [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]], [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]]
