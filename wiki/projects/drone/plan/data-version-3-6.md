---
title: >-
  Data version 3.6: proposed, waiting for the owner's yes
category: projects
tags: [drone, plan, data]
status: proposed
sources:
  - "conversation"
created: 2026-12-11T12:40:00Z
updated: 2026-12-11T12:40:00Z
summary: >-
  A proposed next data version built from what version 3.5's pilot taught: keep the near band, the flown places and the other prints, drop the back-view rule, add close-range other-print look-alikes, and a larger validation batch.
---

# Data version 3.6: proposed, waiting for the owner's yes

**Status:** proposed 2026-12-11; the owner said "not now" the same day. Nothing is rendered or registered until the owner agrees ([[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]). If agreed, these rows go into the new version's `MANIFEST.md` as "Proposed improvements over version 3.5", a smoke test and the chain's dry run (`tools/chain_dry_run.sh`) come first, then a pilot. Back to the [[projects/drone/drone-project-overview|project hub]].

## Proposed improvements over version 3.5

December 12 review — [[projects/drone/findings/finding-167-the-version-3-5-scoreboard-used-155|finding 167]] corrects the validation count. See [[projects/drone/plan/synthetic-quality-execution|execution plan]] for the controlled comparisons.

[[projects/drone/findings/finding-171-changing-the-back-view-rule-affects|Finding 171]] distinguishes row 2's tested training-only ablation from two generator policies. Pick explicitly between a symmetric 30 px back threshold and removal of the override with the older ambiguity margin. Keep the existing test labels as a comparison set in either case.

| # | Change | Expected to improve | Evidence | Judged by |
|---|---|---|---|---|
| 1 | Keep version 3.5's near band (cameras 1.5-4 m), its flown-table places and its body states, snow and sun weights | nothing new; they cost nothing measurable and the near band is where the follow flies | [[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]]: no measurable loss from any of them; [[projects/drone/findings/finding-114-close-range-has-been-the-weak|finding 114]] | the distance report: wearer crops at 2-4 m at least a quarter |
| 2 | **Drop row 3's back-view rule** (80 px of readable print for a firm label on a back view); label backs as version 3.3 did (30 px) | target crops back (178 against 110 in the pilot); backs accepted on the reference clips 16% -> about 40% | finding 118 | targets found at 2% and 5% wrong, area under the curve, backs on the reference clips, all at least the version 3.3 pilot's |
| 3 | **More look-alikes in the same blue with another print, at close range** (2-4 m, all four print variants, sides and fronts where the wearer's print is only just readable) | the print look-alike taking a wrong lock (10 of 30 Gazebo runs) and accepted 62-87% offline | [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]], [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]] (rounds R027b-R030); finding 118 (taking the other prints out raised their acceptance 70% -> 87%) | print look-alike accepted under 10% offline; in Gazebo (`mpfb_print` sets) no wrong follow over 1 s in 10 runs |
| 4 | **A validation batch with at least 60 target crops** (v3.5 used 155 in val1, 14 were in the pilot's own split) | a cut-off that stops swinging between seeds (0.03-0.11 in version 3.5) | [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]], findings 106 and 167 | the cut-off's spread over five seeds under 0.05 |
| 5 | The torso pool cut from the new stills as well (no render) | the torso classifier, which makes the lock at 2.5 m, trained on close views of the new version | [[projects/drone/findings/finding-117-with-the-nodes-own-pipeline-the|finding 117]] | video test set 2 with the node's own pipeline: locked on the wearer in every clip, none on the look-alike |

Every model is also scored on video test set 2 with the node's own pipeline (`tools/score_video_node.sh`) and flown in Gazebo with the print look-alike before it is adopted.

## Left out on purpose

- Row 6 of version 3.5 (a second person in front in the crop, C10): left out by the owner on 2026-12-10.
- A new labelling scheme: the three labels stay.

## Size

A pilot (about 650 stills) and its validation batch first, at the standard sizes (`sim/shirt_render/batch_sizes.py`); about 3-4 hours of rendering on the two NVIDIA processes (measured for version 3.5's pilot and validation batch, 2026-12-10).
