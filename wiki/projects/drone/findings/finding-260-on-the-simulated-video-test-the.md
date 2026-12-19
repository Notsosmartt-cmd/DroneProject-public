---
title: >-
  Finding 260: On the simulated video test the new torso classifier holds the lock in 98 percent of the frames, and version 3.7's crops are no nearer to the real ones
category: projects
tags: [drone, finding, audit]
node: finding
id: 260
number: 260
status: recorded
sources:
  - "conversation"
created: 2026-12-19T13:51:06Z
updated: 2026-12-19T13:51:06Z
summary: >-
  Video test set 2: on the wearer 95.7% of the frames with the old torso classifier, 98.5% with the new one, no clip more than 2 frames worse; version 3.7's crops of the wearer are told from real ones 97% of the time, as 3.6's
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 260: On the simulated video test the new torso classifier holds the lock in 98 percent of the frames, and version 3.7's crops are no nearer to the real ones

Two checks every data version owes, done late for version 3.7 (2026-12-19, 08:42 to 08:51).

## What was found

**1. Video test set 2, through the node's own pipeline** (as [[projects/drone/findings/finding-117-with-the-nodes-own-pipeline-the|finding 117]]; `vision_replay` of build `shirt_node_first42`). Frames locked on the wearer / on somebody else:

| Clip (390 frames) | Today's pair | New torso classifier | and 3.7's run 3 as main |
|---|---|---|---|
| back hold | 362 / 0 | 385 / 0 | 385 / 0 |
| close crossing | 382 / 0 | 385 / 0 | 384 / 0 |
| crossing by the print look-alike | 382 / 0 | 385 / 0 | 385 / 0 |
| group | 379 / 0 | 385 / 0 | 385 / 0 |
| stop and go | 337 / 0 | 385 / 0 | 385 / 0 |
| trees in snow | 382 / 0 | 380 / 0 | 380 / 0 |
| turn-back | 378 / 0 | 385 / 0 | 385 / 0 |
| walk-away at 9 m | 383 / 2 | 383 / 2 | 383 / 2 |
| **all 3120** | **2985** (95.7%) / 2 | **3073** (98.5%) / 2 | **3072** (98.5%) / 2 |

- The new torso classifier gains most where today's loses the lock or finds it late: stop and go (337 to 385) and the back hold (362 to 385). Trees in snow lose 2 frames.
- The look-alike in another print takes no frame with any pair here; in [[projects/drone/findings/finding-117-with-the-nodes-own-pipeline-the|finding 117]] today's pair gave it 7, on an older build. In flight it does take the lock ([[projects/drone/findings/finding-251-in-the-simulated-follow-the-new|finding 251]]).
- Version 3.7's run 3 as the main classifier adds nothing here either.

**2. How far the rendered crops of the wearer are from the real ones** (`tools/audit/render_gap.py`; 50% = cannot be told apart):

| Crops | All sizes: distance, told apart | 150 to 400 px |
|---|---|---|
| version 3.2 | 1.06, 98% | 1.30, 93% |
| version 3.6 | 0.85, 96% | 1.14, 94% |
| **version 3.7** | **0.82, 97%** | **1.15, 95%** |
| real, another draw (the floor) | 0.06, 52% | 0.09, 50% |

The brighter cloth, the wearer from every side and the strangers' clothes did not bring the pictures nearer by this measure. What raised the real score to 81.2% ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]) was what the stills show, not how real they look.

## What this does not show

- The clips are rendered, with the same generator as the training stills; eight clips.
- What the gap consists of; most of it is neither the cloth's brightness nor the views.

## Record

- `python tools/video2_clips.py sim/flights/video2_pairs`, then `tools/video2_pairs.sh`: `tools/audit/results/2026-12-19/video2_pairs.txt`. `render_gap_all.txt` and `render_gap_150_400.txt` beside it.

## Leads to

- Version 3.7's checks are complete. [[projects/drone/plan/data-version-next|What the next version would carry]].
