---
title: "Proposed: what the next data version would carry"
category: projects
tags: [drone, plan, data]
node: plan
id: data-version-next
status: proposed
sources:
  - "conversation: the owner, 2026-12-17 to 2026-12-19"
created: 2026-12-19T13:50:00Z
updated: 2026-12-19T15:02:00Z
summary: "Version 3.7 whole is the base (the owner, 2026-12-19). Every row rests on a gap counted on the real crops and a test: more plain stills of the wearer from every side (back views 40, 52, 60% with a quarter, half, all), strangers in printed and patterned tops, a stranger's box with a piece of the wearer kept as not target; taken out by their tests: relabelled back views, stills only from behind, a pose job. Waits for the owner's yes"
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Proposed: what the next data version would carry

**Status:** the base is decided (the owner, 2026-12-19: "Use 3.7 as the base"); the changes are proposed, nothing is started. A version starts only on the owner's word.

**The base:** the training stills of version 3.7 whole, that is versions 3.2, 3.6.2 and 3.7's first batch (recipe `cls_q_all`, 12,549 crops; for the torso classifier `cls_torso2`). New stills are added to it, nothing of it is replaced. What a new version is compared with: `cls_q_all` (averaged 81.2% on the real photos, 93.2% on the fixed rendered tests). Built by [[projects/drone/plan/data-version-process|the process]]; what came before: [[projects/drone/plan/data-version-3-7|data version 3.7]].

## The rule for a row (the owner, 2026-12-19)

"Be certain that you are adding or implementing changes and photos that will contribute to the quality/accuracy of the models we are training rather than adding more variance of photos out of convenience for generalization." A row is in only with a gap counted on the real crops (and its share of the misses), what training lacks for it, a test on the stills there are before any render where one is possible, and a mark. A row whose test fails is out. The counts: [[projects/drone/findings/finding-262-the-real-crops-by-view-and|finding 262]], [[projects/drone/findings/finding-261-what-version-3-7-still-misses-on|finding 261]], [[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]].

## Rows that stand

| # | Change | The gap, counted | The test on the stills there are | Mark |
|---|---|---|---|---|
| 1 | **More stills of the wearer from every side, plain** ([[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]]) | nine in ten real misses have no heart in view: back views found 60% (38% of the misses), side 76% (36%) | done: a quarter, half and all of version 3.7 gave 40, 52, 60% on real back views, 62, 65, 76% on side views, not levelled off | the rendered back views of the fixed tests (62% and 68% today) +5, fixed tests no loss; the real back and side views reported beside it, able to block |
| 2 | **Strangers with prints and patterns on other colours** ([[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]]) | the real strangers answered highest are a patterned fleece and white prints on dark tops; one dark sweater with a white graphic is called the shirt on 31 of 40 looks, 9 for version 3.2 ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]); prints on strangers fell to 2% of the long-sleeved | none possible: no still has one. Paired stills first, then a comparison set of its own | a test part of 150 crops; seconds on strangers on the node's chain no more |
| 3 | **A stranger's box with a piece of the wearer in it, kept as "not target"** | real strangers over 20% in another's box are let in 2.5% of the time against 1.4% ([[projects/drone/findings/finding-261-what-version-3-7-still-misses-on|finding 261]]) | no render: 156 such crops lie beside the two newest batches, left out by the shared-crop rule; cut into a batch of their own, a recipe with and one without | real strangers let in no more, rendered tests no loss |
| 4 | The cloth from light to dark | the flattest third of the real crops is found 73% against 82%; the measure stands at 22% against the real 28% | paired stills | the count before training; in only if the pairs show it |
| 5 | The look-alike in another print ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]) | one simulated crossing in three | | no priority and no limiter for flying (the owner, 2026-12-19) |

## Rows the counts took out (2026-12-19)

| Idea | Its test | Result |
|---|---|---|
| Call more back views "target" (46% of the rendered ones are "can't tell") | 120 rendered back views by eye, blind to the label | the rule agrees with the eye: of 72 "can't tell" the lettering is clear in 9 |
| Stills only from behind, or back views at the middle sizes | version 3.7's follow job, 312 stills all from behind, against as many plain ones | 37 against 39% on real back views |
| A job for crouching, bending, climbing | version 3.6's pose job on the 85 real crops not upright | 42 against 41%; the number of plain stills took them from 44 to 68% |
| More cover by things | version 3.6's cover job | no gain on any group |
| More front views with the heart | | 97% found already |
| More close, beside or follow stills | their controls | at or under the same number of plain stills |
| The sizes spread evenly, the shade of blue | | failed before version 3.7 |

**What row 1 is counted by, besides finds:** how often the wearer's back views are answered "not target". In the fast simulator "can't tell" from behind costs the follow nothing and a refusal does ([[projects/drone/findings/finding-266-with-the-shirt-answered-as-on|finding 266]]); every single run refuses 27 to 41% of the real back views, version 3.7 no fewer than version 3.2 ([[projects/drone/findings/finding-267-every-single-run-refuses-a-quarter|finding 267]]). Counted on the rendered back views of the fixed tests first, the real ones beside it.

**How row 1 is sized:** a first batch of 2,500 stills with growth sets at a quarter and a half, so that the curve says whether a second batch is worth rendering. The torso classifier is cut from the same stills: on real back views it finds 35% at 5% of strangers, the old one 6% ([[projects/drone/findings/finding-262-the-real-crops-by-view-and|finding 262]]).

**Each change in a comparison set of its own,** the strangers' clothes too: in version 3.7 they were in every new still and could not be told apart from the rest ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).

**Its runs are trained to the last epoch with the last 4 averaged** (`"keep_last_epochs": 4` in every recipe, [[projects/drone/findings/finding-263-a-run-kept-by-validation-is|finding 263]]), and so is version 3.7's set when it is trained again as the one to beat: a run kept by validation is a draw of 57 to 79%.

**Done before any render, on the stills there are:** the averaged main classifier with the new torso classifier on the node's chain and in flight ([[projects/drone/rounds/R044-the-averaged-main-classifier-with-the-new|R044]]); how the run that flies is chosen ([[projects/drone/problems/D19-single-training-runs-differ-by-up-to|D19]]).

**Kept from version 3.7's way of working:** stills added to the best set; one job a still; a calibration batch and the count before training; marks first, the real photos able to block; growth sets; averaged models for scoring; the main and the torso classifier trained from the same stills and judged as a pair (rules 23 to 27 of the process, [[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]).

## For the owner

1. **Decided 2026-12-19:** version 3.7, all of it, is the base. It finds the wearer on 81.2% of the real photos against 69.0 (3.6) and 70.4% (3.2), and the whole does better than any part.
2. Open: when to start it, and with which of rows 1 to 4.

Nothing in the drone's first flights waits for this version.
