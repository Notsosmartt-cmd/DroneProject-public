---
title: >-
  Finding 279: Row 3 fails its test: a stranger's box with a piece of the wearer, added as not target, does not lower how often such strangers are let in
category: projects
tags: [drone, finding, audit]
node: finding
id: 279
number: 279
status: recorded
sources:
  - "conversation"
created: 2026-12-20T18:44:18Z
updated: 2026-12-20T18:44:18Z
summary: >-
  The 106 left-out crops of strangers with a piece of the wearer, added to version 3.7's set as labelled, change how often such rendered strangers are let in by -0.5 points (-2.4 to +1.5); all 154 by -1.3 (-3.7 to +0.8) and cost the wearer 3 points where somebody stands in the box. Row 3 is out; the real gap is one clip and one companion, who also wears the patterned fleece
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 279: Row 3 fails its test: a stranger's box with a piece of the wearer, added as not target, does not lower how often such strangers are let in

*2026-12-20, 11:02 to 13:45. The owner: "Only test row 3". Problem [[projects/drone/problems/C31-a-strangers-box-that-holds-a-piece|C31]]; marks written and committed (eae65d5) before any training. No render: the crops were cut from stills there are.*

## What was found

Version 3.7's training set (`cls_q_all`) against the same set with the strangers' crops the shared-crop rule had left out, five runs each (seeds 6 to 10) at 192 px, trained to the last epoch with the last 4 averaged.

| Mark | 3.7's set | **+ 106 (the stranger the larger): decides** | + all 154 |
|---|---|---|---|
| 1. Rendered strangers with a piece of the wearer let in (214 crops); wanted: clearly fewer | 7.1% | 6.6%: **-0.5 (-2.4 to +1.5), missed** | 5.8%: -1.3 (-3.5 to +0.9), missed |
| 2. Fixed rendered tests, the wearer found; no clear loss | 92.4% | 92.3%: -0.1 (-2 to 2), met | 93.2%: +0.7 (-1 to 3), met |
| 3. The wearer with somebody on 10% and more of the box (146); no clear loss | 92.1% | 91.4%: -0.7 (-4.1 to +2.9), met | 89.0%: -3.0 (-6.6 to +0.1), met narrowly |
| 4. Real photos, the wearer found (can only stop it) | 75.3% | 71.0%: -4.3 (-9 to 1), no clear loss | 71.6%: -3.7 (-9 to 1), no clear loss |
| Real strangers let in, the wearer on 20 to 50% of the box (132) | 13.5% | 11.1% | 10.6% |
| the same, half and more (57) | 23.9% | 21.1% | 21.1% |
| Real strangers let in, nobody else's box on it (1,785) | 2.9% | 3.9% | 2.6% |

1. **The row fails its own mark.** With the 106 crops the rendered strangers it was made for are let in as often as before; the range lies around zero. With all 154 the move is a little larger and still not clear, and the wearer is found 3 points less often where somebody stands in the box, as the look by eye expected of the 48 crops that are mostly the wearer.
2. **On the real photos nothing moves beyond the noise:** two or three points fewer of the strangers with the wearer in the box, and four points fewer of the wearer found, neither clear.
3. **Why so little:** the set already held 997 "not target" strangers with some of the wearer in the box, 273 of them with 10% and more; 106 more are 1.2% of its 8,577 "not target" crops. The lesson was there.
4. **The real gap is probably not this at all.** Nearly all real strangers let in with the wearer in the box are one clip (the park) and one companion, the person in the patterned fleece whom the classifiers take for the wearer alone as well ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]). With one companion the two cannot be told apart; the pattern is row 2's matter.

## What this does not show

- That such crops could never help: stills made for it (a stranger in front of the wearer, half hidden) were not rendered. Nothing counted here asks for them.
- The pair and the node's chain: these are the main classifier's crop scores.

## Record

`sim/shirt_render/shared_cut.py` (the cut: all 156 boxes found again as in the first cut), recipes `cls_r3_less`, `cls_r3_all`, `tools/chain_row3.sh`; `tools/audit/results/2026-12-20/row3_compare_192.txt`, `row3_rendered_192.txt`, `row3_real_192.txt`. Trainings 11:37 to 12:28 and 12:59 to 13:41, beside the other session's flights.

## Leads to

Row 3 is out of [[projects/drone/plan/data-version-next|the next version]]; C31 dropped. The batches `shared1` stay in the two pools as cut; no standing recipe reads them.
