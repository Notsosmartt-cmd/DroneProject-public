# Torso pool 2 (`torso2_2026-12-18_upper_body`)

Upper-body crops for the node's torso classifier, cut from stills already rendered: the owner, 2026-12-18, "retrain the torso classifier on 3.7's pictures and test the pair" (wiki D18). No render. Made by `sim/shirt_render/torso_cut.py --pool`, registered as `torso2` in `data_pools.json`.

- Sources (read only): version 3.6.2 batches `first` and `modtest`, version 3.7 batches `first` and `modtest`, version 3.6 batch `val1`. One batch here for each.
- Who and what is cut: as torso pool 1 (people the stock detector finds 200 px tall or more, rows 10 to 58% of their box, padded to a square).
- Labels: the sources' own rule measured inside the torso box, with their 30 px for a firm back and their shared-crop rule. Torso pool 1 asks 80 px of a back, so a back with 30 to 80 px of readable print is "can't tell" there and firm here. Both are scheme `evidence3`, and the recipe uses both pools, as the main classifier's recipe uses version 3.2 beside 3.6.2.

## Proposed improvement over the torso classifier of 2026-12-10 (`cls_torso1_128`)

| Change | Expected | Evidence | Judged by |
|---|---|---|---|
| The stills of versions 3.6.2 and 3.7 added to those of 3.2 and 3.3's pilot (`cls_torso2`) | fewer strangers taken for the wearer close up; the wearer from behind confirmed at least as often | wiki finding 243: today's torso classifier calls one patterned fleece the shirt on 80% of crops; it was trained on 176 wearer crops and 629 of other people | the marks below |
| Control: the old stills with the new validation crops (`cls_torso2_old`) | tells the new stills apart from the new validation | | beside it |

No stranger in these stills wears a patterned top that is not blue (wiki C30), so the fleece itself may stay a problem.

## Pass marks (written 2026-12-18 before anything was cut or trained)

The pair is the main classifier and the torso classifier by the node's rule: the torso's "target" counts where the main one says "can't tell". Five runs each, 128 px, 95% ranges; `tools/audit/torso_pair.py`.

1. **Rendered test people 200 px and taller (the judge)**, main classifier version 3.7, the new torso classifier against the old: the wearer from behind called "target" no less often, and strangers called "target" no more often (a miss: 3 points or more for the wearer, 1 point or more for strangers, with the range clear of zero).
2. **Real photos of people 200 px and taller:** they can stop it and pass nothing. A clear loss is fewer wearers or more strangers with the whole range on the wrong side of zero.
3. **The node's chain on the real clips** (a reference, nothing picked on it): version 3.7's five runs with the new torso classifier spend on strangers no more than without any torso classifier (44 s on average) and are on the wearer at least as often (62.6%).
4. **To go on the drone,** as in version 3.7's mark 3: one pair on the wearer at least 67.7% and on others at most 35 s; then the close follow and the look-alike crossings in Gazebo.

The torso run used on the chain is picked on the rendered validation crops alone: the one that finds most of the wearer when 2% of the others are let through, the lower number at a tie.

## Results

**Cut (20:39 to 20:43) and trained (20:43 to 21:09).** Training crops, the wearer / others / can't tell: 287 / 893 / 108 from version 3.6.2 and 599 / 1,996 / 77 from 3.7, added to 176 / 629 / 132 of torso pool 1. Five runs of `cls_torso2_128` and of the control. Picked on the rendered validation crops: run 3 (90.2%).

**Marks 1 and 2 (21:13, `tools/audit/results/2026-12-18/torso2_pair.txt`),** called "target" by the pair, main classifier version 3.7, five runs:

| | Old torso classifier | Control | New | Change, new against old |
|---|---|---|---|---|
| Rendered: the wearer from behind (335) | 65.8% | 65.7% | **91.5%** | +25.7 (20 to 32) |
| Rendered: strangers (1,479) | 1.9% | 1.9% | 1.8% | −0.1 (−1.0 to 0.8) |
| Real: the wearer (608) | 70.2% | 69.9% | 67.2% | **−3.0 (−5.6 to −0.5)** |
| Real: strangers (1,479) | 9.3% | 9.0% | **4.4%** | −4.9 (−10.7 to −1.3) |

- **Mark 1 met,** by far; the control shows it is the new stills, not the validation.
- **Mark 2 missed as written:** the wearer is found a little less often on the real photos with the whole range below zero, while strangers are taken for them half as often. By itself the old torso classifier calls 29.6% of real strangers the wearer, the new one 5.7% (the wearer 69.3 and 50.8%). The mark did not foresee a trade of one for the other; it stays a miss.

**Marks 3 and 4 (22:12, wiki finding 248),** the node's chain with torso run 3: version 3.7's five runs 62.7% / 62 s, 61.5 / 44, 68.5 / 34, 66.9 / 34, 64.9 / 40, on average 64.9% on the wearer and 43 s on others. **Mark 3 met; the chain half of mark 4 met by run 3.** Today's main classifier with it: 68.3% and 29 s. The simulated follow flights of mark 4 wait for the owner's word on mark 2.

**2026-12-18, the owner: "Accept and fly it".** Mark 2 stays a miss and does not stop the classifier. Mark 4's simulated flights: wiki round R042.

**Mark 4's simulated flights (2026-12-19, wiki round R042, finding 251):** the follows met for both pairs (12 of 12; from behind 99 and 100%), the look-alike crossings missed (5 and 6 of 15 against 4). Not on the drone without the owner's word.

**Adopted in the simulator (2026-12-19, round R043, finding 255):** run 3, as `shirt_cls_torso2_128_s3`. For the drone it waits for the owner's yes.
