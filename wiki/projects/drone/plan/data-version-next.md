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
updated: 2026-12-20T18:56:10Z
summary: "Version 3.7 whole is the base (the owner, 2026-12-19). Reviewed 2026-12-20: the largest gap is the wearer's real back refused at the follow's sizes (13 to 26% on the drone's own pictures with right boxes, 1 to 7% rendered), which no rendered test sees; in flight the chip's high boxes double it; more plain stills raise real finds but not refusals; rows 2 and 5 are one weakness (any light print reads as the shirt); row 3 failed its test on the stills there are and is out. Nothing is rendered; waits for the owner's yes"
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

## Reviewed 2026-12-20 (the owner: "review and evaluate version 3.7 ... evaluate the current open items")

Counts: [[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]] (the waiting candidates on version 3.7), [[projects/drone/findings/finding-275-at-the-follows-sizes-the-rendered|finding 275]] (the wearer's back refused, rendered against real), [[projects/drone/problems/C31-a-strangers-box-that-holds-a-piece|C31]] (row 3).

| Row | What the review found | Stands? | Next step, without a render |
|---|---|---|---|
| 1. More plain stills from every side | Raises real finds (back 40, 52, 60%) but single runs of version 3.7 refuse as many real back views as version 3.2 (29 to 41% against 27 to 37%, [[projects/drone/findings/finding-267-every-single-run-refuses-a-quarter|finding 267]]). Rendered back views from 200 px are found in 95% and refused in 1 to 7% already; the fixed tests' back views are small ones | **yes for finds, not shown for refusals; its mark is wrong** | count the refusals of real back views on the growth sets there are (a quarter, half, all): if they do not fall, the row buys finds only |
| 2. Strangers with prints and patterns, and 5. the look-alike in another print | **One weakness:** a light print on a top reads as the shirt. Rendered, the blue look-alike in another print is let in 12.5%, unchanged over three versions, and is 59 of 106 strangers let in. Real, white prints on dark tops rose from 9 to 31 of 40 looks when version 3.7 cut strangers with prints from 12 to 18% of the long-sleeved to 2% ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]). The patterned fleece is settled by the new torso classifier | **yes, as one row;** the real count is thin (two people, 16 labelled seconds) | the crops of strangers with another print there are, weighted up in a recipe: do the real strangers with prints and the rendered look-alike fall, with no loss of the wearer? |
| 3. A stranger's box with a piece of the wearer | **Tested and failed** ([[projects/drone/findings/finding-279-row-3-fails-its-test-a|finding 279]]): the 106 left-out crops change how often such rendered strangers are let in by -0.5 points (-2.4 to +1.5); all 154 by -1.3 (-3.5 to +0.9) and cost the wearer 3 points. Training already held 997 such crops. The real gap is one clip and one companion, the person in the patterned fleece | **out** | none: the pattern is row 2's matter |
| 4. The cloth from light to dark | Not counted again | as before | a tone step on the stills there are (`view_steps.py`, as training test T7), before any paired stills |
| **6. New: the wearer's real back is refused** | From 200 px up refused on 17 to 32% of the phone's crops and, with right boxes, on 13 to 26% of the drone camera's own ([[projects/drone/findings/finding-281-with-the-boxes-the-drone-uses|finding 281]]); 1 to 7% of rendered ones; Gazebo does not show it. In flight 52%: more than half of that is the chip's boxes sitting too high ([[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]), not data | **the largest gap for data, smaller than it looked; the boxes come first** | the boxes put right on the drone (not a data matter); then cover parts of the refused crops and see where the refusal goes away |

**Waiting candidates counted again** (finding 274): closed on version 3.7: sun ([[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]]), far front views ([[projects/drone/problems/C11-far-front-views-in-the-follow-called|C11]]), the same cloth without the print ([[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]]). Still there on rendered crops, with no real count: falling snow ([[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]], 5.1 against 2.0%). Winter Forest ([[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]]) is back views.

**What the rows are judged by has a hole:** the rendered tests cannot see row 6, the real photos may not pass anything, and a single run's real score is a draw. Since 2026-12-20 the drone camera's own pictures are labelled (pool `real_drone_2026-12-19_20`, test only, 77 readable daylight backs, [[projects/drone/findings/finding-281-with-the-boxes-the-drone-uses|finding 281]]): reported beside the phone's for every model from now; whether they may stop a version as the phone's do is the owner's to say.

## Rows the counts took out (2026-12-19)

| Idea | Its test | Result |
|---|---|---|
| A stranger's box with a piece of the wearer kept as "not target" (row 3, [[projects/drone/problems/C31-a-strangers-box-that-holds-a-piece|C31]]) | 106 such crops cut from the stills there are, added to version 3.7's set, five runs a side | such strangers let in 7.1 to 6.6%, -0.5 (-2.4 to +1.5) ([[projects/drone/findings/finding-279-row-3-fails-its-test-a|finding 279]], 2026-12-20) |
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
2. Open: when to start it, and with which rows. After the review of 2026-12-20 none is ready to render: row 3 failed its test and is out, rows 1, 2 and 4 each have a test on the stills there are, and row 6 needs its cause named first.

Nothing in the drone's first flights waits for this version.
