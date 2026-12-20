---
title: >-
  C31: A stranger's box that holds a piece of the wearer is taken for the wearer
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C31
area: data-candidate
status: dropped
track: software
sources:
  - "conversation"
created: 2026-12-20T16:07:23Z
updated: 2026-12-20T18:44:49Z
summary: >-
  Row 3 of the next data version, tested without a render and dropped: 106 strangers' crops holding a piece of the wearer, added to version 3.7's set, change how often such strangers are let in by -0.5 points (-2.4 to +1.5)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# C31: A stranger's box that holds a piece of the wearer is taken for the wearer

## Evidence

Counted 2026-12-20 (`tools/audit/shared_box_gap.py`, `shared_box_rendered.py`), version 3.7 at 192 px, five runs trained to the end with the last 4 epochs averaged, each at its own cut-off:

| A stranger's crop | Crops | Taken for the wearer |
|---|---|---|
| real, nobody else's box on it | 1,785 | 2.9% |
| real, only another stranger on it | 979 | 1.9% |
| real, the wearer on under 20% of it | 149 | 10.2% |
| real, the wearer on 20 to 50% | 132 | 13.5% |
| real, the wearer on 50% and more | 57 | 23.9% |
| rendered, no wearer in it | 2,689 | 1.5% |
| rendered, 10% and more of it wearer | 169 | 4.4% |
| rendered, left out by the shared-crop rule | 70 | 30.6% |

- The gap is the **wearer** in the box, not another person as such. The 2.5 against 1.4% of [[projects/drone/findings/finding-261-what-version-3-7-still-misses-on|finding 261]] counted anybody's box and hid it.
- Nearly all of the real ones are one clip (the park) and one companion.
- Training is not empty of such crops, as finding 261 says: 997 "not target" strangers of versions 3.6.2 and 3.7 hold some of the wearer, 273 of them 10% or more. Only those where the stranger fills less than twice what the wearer fills are left out.

## Candidate

The 156 crops left out are cut from the stills there are into a batch of their own in each pool (`shared1`, `sim/shirt_render/shared_cut.py`): all 156 boxes found again as in the first cut, 2 in the print band, 154 cut, labelled by the version's own rule: 117 not target, 37 can't tell.

By eye: where the stranger is the larger (86 not target, 20 can't tell) the picture is a stranger with some of the wearer at the edge. Where the wearer is the larger (31 and 17) it is mostly the wearer in front, heart in view: "not target" there contradicts the wearer's own crop. So two recipes:

- `cls_r3_less`: version 3.7's set and the 106 where the stranger is the larger. **This one decides the row.**
- `cls_r3_all`: version 3.7's set and all 154, the row as it was written.

## Tested so far

Written 2026-12-20 before any training. Runs 6 to 10 at 192 px, `"keep_last_epochs": 4`, against the same five seeds of version 3.7's set (`cls_q_all_keep4_192`). The row stands if all hold for `cls_r3_less`:

1. Rendered strangers with a piece of the wearer (214 crops, "THE MARK" of `shared_box_rendered.py`) are let in less often, the whole 95% range of the change below zero.
2. The fixed rendered tests (`compare_versions.py`): no clear loss, and not more than 3 points down.
3. The wearer's own crops with somebody on 10% and more of them (146 crops): no clear loss, and not more than 5 points down.
4. The real photos can only stop it: a clear loss of the wearer, or strangers with the wearer in the box let in clearly more often.

## History

- 2026-12-20: gap counted, crops cut, marks written, training started.
- 2026-12-20, 11:45: the second training (`cls_r3_less`) taken out of the queue for the other session's flights (their word); it is started again when they have landed.
- 2026-12-20, 12:32: **`cls_r3_all` (all 154 crops), five runs, against version 3.7's set** (`tools/audit/results/2026-12-20/row3_all_*_192.txt`). It is not the recipe that decides the row.

  | Count | 3.7's set | with all 154 | Change |
  |---|---|---|---|
  | Mark 1: rendered strangers with a piece of the wearer let in (214) | 7.1% | 5.8% | -1.3 (-3.7 to +0.8): not clear |
  | the same with every left-out crop (239) | 12.1% | 9.7% | -2.3 (-5.0 to 0.0) |
  | Mark 2: fixed rendered tests | 92.4% | 93.2% | +0.7 (-1 to 3): no loss |
  | Mark 3: the wearer with somebody on 10% and more (146) | 92.1% | 89.0% | -3.0 (-6.6 to +0.1) |
  | Real photos, the wearer found | 75.3% | 71.6% | -3.7 (-9 to 1): no clear loss |
  | Real strangers let in, the wearer on 20 to 50% / half and more of the box | 13.5 / 23.9% | 10.6 / 21.1% | |

  A small move the right way on the strangers, not clear of zero, and about as much lost on the wearer where somebody stands in the box: what the look by eye expected of the crops that are mostly the wearer.
- 2026-12-20, 13:45: **`cls_r3_less` (the 106 crops), the recipe that decides: mark 1 missed,** 7.1 to 6.6%, -0.5 (-2.4 to +1.5); marks 2 and 3 met, the real photos no clear loss and no gain ([[projects/drone/findings/finding-279-row-3-fails-its-test-a|finding 279]]). **Dropped:** a row whose test fails is out. The batches `shared1` stay as cut; no standing recipe reads them.
