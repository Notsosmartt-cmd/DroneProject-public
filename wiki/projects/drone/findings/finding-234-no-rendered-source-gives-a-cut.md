---
title: >-
  Finding 234: No rendered source gives a cut-off that holds on real strangers once version 3.6's stills are trained on; averaging steadies it
category: projects
tags: [drone, finding, audit]
node: finding
id: 234
number: 234
status: recorded
sources:
  - "conversation"
created: 2026-12-17T17:52:00Z
updated: 2026-12-17T17:52:00Z
summary: >-
  The cut-off picked at 2% of rendered strangers on the model's own validation, on version 3.2's, on version 3.6's or on generators never trained on (3.5 and 3.3) lets 5 to 9% of real strangers through for models trained with version 3.6.2's stills and 0.6 to 0.9% for version 3.2's alone; averaged models move it 0.03 to 0.08 between runs against 0.06 to 0.42
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 234: No rendered source gives a cut-off that holds on real strangers once version 3.6's stills are trained on; averaging steadies it

## What was found

Row A3 of [[projects/drone/plan/data-version-3-7|data version 3.7]] (problems [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]], [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]], [[projects/drone/problems/D3-wrong-accepts-are-over-the-2-percent|D3]]): each training run's cut-off picked so that 2% of other people's rendered crops pass, on four sources, then read on the real photos of 2026-12-12 (729 wearer crops, 3,739 of other people; read only, nothing picked on them).

| model | source (targets) | cut-off, runs | spread | real wearer found | real others through |
|---|---|---|---|---|---|
| version 3.2's stills, single runs | own = version 3.6's val1 (160) | 0.73 (0.53-0.95) | 0.42 | 52.7% | 0.9% |
| | version 3.2's validation (48) | 0.24 | 0.09 | 67.1% | 3.3% |
| | generators never trained on, 3.5 and 3.3 (182) | 0.78 | 0.16 | 52.1% | 0.9% |
| the same, averaged | own | 0.45 | 0.08 | 55.2% | 0.7% |
| | never trained on | 0.45 | 0.06 | 54.8% | 0.6% |
| with version 3.6.2's stills, single runs | own | 0.15 (0.11-0.17) | 0.06 | 67.2% | **7.0%** |
| | version 3.2's validation | 0.38 (0.10-0.74) | 0.64 | 62.6% | 5.1% |
| | never trained on | 0.10 | 0.11 | 69.8% | **8.7%** |
| the same, averaged | own | 0.27 | 0.05 | 72.8% | **5.1%** |
| | version 3.2's validation | 0.44 | 0.07 | 62.6% | 1.8% |
| | never trained on | 0.26 | 0.03 | 73.6% | **5.4%** |

1. **Where the cut-off comes from does not fix the real strangers.** With version 3.6.2's stills in training, every rendered source with enough crops gives a cut-off that lets 5 to 9% of real strangers through, the never-trained-on generators no better than the model's own validation. The one source near 2% (version 3.2's validation, 1.8% averaged) holds 48 targets and moves 0.64 between single runs. The cause is the one in [[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]: real strangers score higher than rendered ones for these models, so any rendered 2% is a looser real cut-off. It is fixed in the stills (version 3.7 rows 1 and 4), not in the pick.
2. **Averaging steadies the cut-off** (D2's mark: under 0.05 between runs): 0.03 to 0.08 for averaged models, 0.06 to 0.42 for single runs; on the never-trained-on generators 0.03 and 0.06.
3. **Version 3.2's stills alone keep real strangers under 1%** at every source but its own small validation set: their cut-off is stricter on real pictures than the 2% asked for, which costs wearer crops (52 to 55% found).

The second half of row A3, answers on one scale before the lock, is `tools/audit/one_scale.py`: a model's ln(p_target / p_not) shifted by one number so that the value 2% of rendered strangers pass is today's model's (+2.07 for version 3.2's averaged model, +2.51 for the brighter-shirt averaged model on base36); its export for the node answers within 0.001 of the shifted weights.

## Record

- 12:45 to 12:49: `python -I tools/audit/cutoff_source.py cls_p_base_192 cls_p_base_soup4_192 cls_p_all_192 cls_p_all_soup4_192` (NVIDIA lane). Output: `tools/audit/results/2026-12-17/cutoff_source.txt`; the new sources' answers in `runs/audit/scoreboard/NAME/cutoff_seedN.npz`.
- `one_scale.py`: `tools/audit/results/2026-12-17/one_scale_*.txt`; weights and exports in `sources/downloads/yolo/scaled/` (git-ignored). The export needs ncnn and pnnx, which this PC's Python lacks; they were installed into a folder of their own and only those two packages put on the path (`NCNN_PKGS`), so the system's torch stays.

## Leads to

- C3, D2, D3: answered; what is left of the real strangers is [[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]] and [[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]].
- The real-clip chain with models on today's scale (training tests, step 6).
