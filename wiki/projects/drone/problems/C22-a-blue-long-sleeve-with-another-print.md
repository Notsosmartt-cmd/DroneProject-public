---
title: >-
  C22: A blue long-sleeve with another print is the look-alike accepted most often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C22
area: data-candidate
status: open
lane: a data version
track: software
blocked_by: ""
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:58:57Z
updated: 2026-12-10T08:01:13Z
summary: >-
  The look-alike in a blue long-sleeve with another print is called target on 6.8% of its test crops, the highest of any role; training has one other print image.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C22: A blue long-sleeve with another print is the look-alike accepted most often

**Status:** open (in version 3.5, agreed 2026-12-10) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More not-target people in a blue long-sleeve top with some other print, with several other prints (letters, a logo, stripes on the sleeve) at the sizes and views where the target's own print is only just readable.

## Evidence

Version 3.2's 128 px classifier, five seeds, the test crops of version 3.2 and the version 3.3 pilot (`tools/audit/slice_scores.py`): 6.8% of 77 crops of the look-alike with another print (`print_long`) are called target, the highest of any role (the same cloth without the print 4.7%, navy long-sleeve 2.2%, other blue long-sleeve 2.0%, other colours 0.4%, blue short-sleeve 0%). The version 3.3 pilot's own classifier (192 px, five seeds, trained on the pilot alone with 54 crops of this look-alike) accepts it on 28.8%. It is the same cloth with one other white print (`make_other_print.py`), so it differs from the target only in what the print says.

## Tested so far

The existing v3.5 checkpoints' validation cap still accepts 46.5% of definite broad-test alternate-print negatives and 10.0% in the pilot test. The 2–4 m pilot slice has only five definite alternate-print test crops. The proposed v3.6 render remains pending. [[projects/drone/findings/finding-180-the-validation-cap-leaves-the-broad|180]].

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-11: measured in flight. In Gazebo the print look-alike (`mpfb_print`, rounds R027b-R030) took a wrong lock for over 1 s in 10 of 30 hover runs (up to 15 s), the classifiers answering "target" on it at close range; no lock option removed it (problem L13). This is now the largest wrong-follow risk measured.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]] · goes with [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]]
