# Version 3.7: the wearer from every side, the follow's own view, strangers dressed as real ones

Approved by the owner on 2026-12-18: six changes, without the even-sizes row (its test before any render failed, wiki finding 236). The plan: wiki page `data-version-3-7`. Its stills are added to versions 3.2 and 3.6.2 in training; nothing of those is replaced.

## Proposed improvements over version 3.6 (as rendered again, 3.6.2)

| # (plan row) | Change | Expected to improve | Evidence | Judged by | Result |
|---|---|---|---|---|---|
| 1 (row 1) | Plain stills show the wearer from every side, about a third from behind (job `plain`) | the real photos; no lesson that a blue top from behind is never the wearer | findings 225 and 231: no wearer from behind in 3.6.2's plain stills; back stills added won back +5.0 (1 to 9) on the averaged models | `core` against base + the same number of 3.6.2's plain stills: real photos at least +5, fixed tests no loss | real +4.2 (0 to 9), just under the mark; in place of 3.6.2's plain stills +6.2 (2 to 11). **Kept** |
| 2 (row 2) | A job for the follow's own view: 1.5-3.5 m, the camera 1.5-2.6 m up looking down 15-35 degrees, the wearer walking away (job `follow`) | the lock while the drone follows 2.5 m behind | finding 224: 1 such crop in 1,425, none with a firm label | its own test part at least +7 against the same number of plain stills; in Gazebo no drop of the lock while the wearer walks straight on | own part +1.8 (−2 to 5): **missed**; real −1.2 |
| 3 (row 4) | Strangers in the tops real ones wear: about half dark, few blue; no look-alike of the base taken out | wrong accepts of ordinary people | finding 224: blue 42% of rendered strangers, 3% of real; dark 18% against 44%. Finding 231: 6.4% of real strangers over the cut-off against 0.9% | wrong accepts on the real crops by top: dark no worse than 1.4%, blue no worse than version 3.6's | dark 2.1%, blue 4.3%: **both missed**; all real strangers over the own cut-off 1.8% against 5.1% |
| 4 (row 5) | 350 more close stills | the print's detail | finding 225: 69.1% on the real photos against 60.8% for as many plain stills | real photos and its test part not lower with 600 close stills than with 250 | own part +1.0, real −3.7 (−7 to 1): no gain |
| 5 (row 6) | 280 more beside stills | whoever stands beside the wearer | finding 225: 68.0% against 60.8% | as change 4 | own part 0.0, real −1.3 (−5 to 3): no gain |
| 6 (row 7) | The cloth as bright and as shaded as the real one; look-alikes of the same cloth alike | the strongest sign of a real miss | finding 227: found 72 / 67 / 62% by thirds of cloth brightness; finding 232 | cloth brightness and shade of the new wearer crops inside the real crops' middle half (31-51% and 16-39%) at the median, `tools/audit/version_mix.py` | brightness 42%, shade 22%: met |
| 7 (row 8) | A test of at least 150 firm targets for each of the two new jobs, rendered once | results that decide | 3.6.2's jobs had 65 to 102 | the count, before any training | 182 and 230: met |

## Not in this version

- The sizes spread evenly (plan row 3, C27) and the shade of blue (C14): dropped, both failed their tests.
- Brightening the cloth in training (finding 233): not taken up; unproven on the node's chain, where it ran only with shifted answers.
- Trees, snow and far front views (C17, C18, C11): a later version.
- The look-alike with another print at close range (C22): its Gazebo test comes first (L13).
- Real pictures in training, or used to work out the model's inner averages: left out; the owner has not allowed either.

## Pass marks (written 2026-12-18, before any training)

Rules and ranges: `sim/shirt_render/compare_rules.json`, with the real photos able to block (the owner, 2026-12-18). Five runs each; versions and jobs are compared on averaged models, with the single runs beside them.

1. **The version** (`all` against `base`): no loss of 3 points or more with the range clear of zero on the fixed rendered tests, none on 3.6.2's module test, and each new test part at least +7 with the range clear of zero.
2. **The real photos can block it** (the owner, 2026-12-18: "Yes, let it block"): a clear loss (the whole 95% range below zero) stops the version; the real photos never pass, pick or tune anything. Checked for `all` against `base`, and against version 3.2's stills with the same validation set (`cls_p_base_192`, 65.2%; averaged `cls_p_base_soup4_192`, 70.4%). Read on the single runs and on the averaged models; a clear loss on either blocks. Version 3.6 is why: −6.9 (−14 to −1) on its single runs, but −1.4 (−7 to 4) averaged, and a single run is what flies. `tools/audit/compare_versions.py` prints it as REAL PHOTOS.
3. **To go on the drone:** one single run at 128 px (the node's size: wiki finding 238), through the node's whole chain on the real clips with its answers as trained: on the wearer at least today's 67.7% of the time, on others at most today's 29 s plus about 6 s; then video test set 2 and the look-alike crossings in Gazebo (L13).
4. **The mix, counted before training; a miss stops it:** the wearer from behind in 30 to 40% of the plain stills; at least 100 firm training crops of the wearer for each job; 150 in the test for `follow` and for `plain`; blue tops under a quarter of the other people in the whole training set; at least half of the wearer's firm crops plain (upright, nothing worn, uncovered, nobody beside, any side).
5. **Steadiness:** the spread between runs on the real photos reported, not wider than the base's.

## Batches

| Batch | For | Stills |
|---|---|---|
| `calib` | what the label rule gives, every job in every place; test only | 156 |
| `first` | training: 700 plain, 420 follow, 350 close, 280 beside | 1,748 |
| `modtest` | the test: 400 follow, 350 plain, strangers drawn as in versions 3.2 and 3.6.2 so it is no easier than the old tests | 750 |

## Results

**Paired stills (2026-12-18, street, 8 stills a side, `runs/pairs_v3.7`, not a pool):**

- With the new options off, the generator gives version 3.6.2's stills again to within the renderer's own noise: 0.17 of 255 on average (21 at most) against 0.15 (20 at most) for the untouched code.
- Changes 1 and 3 do what they say. Change 2: the wearer from behind at 2.2 to 3.8 m, sleeve lettering in view on most.
- Change 6: a gain of 1.0 to 1.9 on the cloth raises its brightness from 32 to 40% on these stills; 1.2 to 2.6 gives 44%. The first is used: 3.6.2's whole batch stands at 37%, so about 45% is expected against the real 44%. **The range from light to dark did not widen** (21 to 19%) with folds shaded 10 to 20 mm deep in place of 6 to 16: the second half of plan row 7 is not solved by this setting.

**Smoke test (2026-12-18):** 26 of 26 stills, two in every place, no generator error. No crash of Blender. The stops were the queue's own, under 10 GB of free memory beside other programs.

**Calibration batch (156 stills, test only, 03:31 to 04:23):**

| Job | Stills | Firm wearer crops | For each 100 | At this yield, training / test |
|---|---|---|---|---|
| plain | 67 | 36 | 54 | 376 / 188 |
| follow | 65 | 31, all from behind, 660 px | 48 | 200 / 191 |
| close | 13 | 10 | 77 | 269 |
| beside | 11 | 4 | 36 | 102 |

- The yields hold for every job. By eye the labels are right: a back with readable sleeve lettering is "target", one without "can't tell". "Beside" is expected just over its mark of 100, from 11 stills only.
- **Two settings were corrected before the first batch.** Blue tops would have been 26.7% of the other people in the whole training set (mark: under 25): teal and purple tops read as blue in shade. They are out of the new strangers' colours, the new strangers' blue roles are halved, and every plain still with a group holds one more person.
- **The cloth:** brightness 39% (30 to 50), near the real 44% (31 to 51), but 7% of the wearer's crops were burnt pale against 1.6% of the real ones. Over 2.8 in all (value times gain) the cloth gets paler, not brighter, so that is now the most.
- A wearer's shirt that looks beige is the light: sun 3 degrees up. Crops with no blue in the shirt: 6% here, 8% in 3.6.2, 12% in 3.2, 7% of the real ones.
- **Checked again on 52 of the same stills and seeds** (`runs/pairs_v3.7/recal`, not a pool), before and after the corrections: pale shirts 8 of 42 to 0 of 43; brightness 41 to 46%, saturation 52 to 56% (real 56%); strangers' tops dark 33 to 39% (real 44%), blue 20 to 7% (real 3%), which puts blue at 22.8% of the whole training set. The range from light to dark inside the cloth is still short (19%, real 28%). Batch `calib` itself keeps the first settings; batches `first` and `modtest` have the corrected ones (`env_render.py`, `V37_LOOK`, `STRANGERS_V37`).

**First batch, the training half (1,748 stills, 2026-12-18, 04:37 to 11:42; crops 12:06):** the PC stopped at 11:57, while the test batch rendered; all 3,496 pictures of this half pass their checksums and its crops were cut again afterwards. Blender crashed in 48 runs (2.7 for each 100 stills); each was made again from its seeds (D15, S9).

| Mark 4, training half | Counted | Wanted |
|---|---|---|
| The wearer from behind, plain stills | 32.2% of 583 | 30 to 40% |
| Firm wearer crops: plain / follow / close / beside | 394 / 202 / 185 / 116 | 100 each |
| Blue tops among the other people, whole training set | 24.8% of 8,491 (new stills 10.2%, base 37.4%) | under 25% |
| Plain from any side, of the firm wearer crops | 1,833 of 2,264 (81%) | 50% |

- Dark tops on the other people: 35.6% of the new ones, 27.2% of the whole set (real 44%).
- The cloth (change 6), 822 crops: brightness 42% (31 to 51), real 44% (31 to 51); saturation 55% (44 to 67), real 56% (50 to 69); light to dark 22% (16 to 32), real 28% (16 to 39): all three medians inside the real middle half.
- Camera distance (`tools/audit/results/2026-12-18/v37_distance.txt`): 42% of the wearer's crops at 2 to 4 m, where the follow spends 74% of its time, 280 of them back views; the camera 2 to 3 m up in 35%.

**First batch, the test half (750 stills, 11:44 to 14:40; crops 14:41):** 182 firm wearer crops for `follow` (all from behind, 652 px) and 230 for `plain` (52 from behind, 112 px); 150 wanted for each. **Every mark of mark 4 is met;** training started at 14:41.

**Training:** `cls_q_all` with four processes preparing its pictures, as every model before it; the ten comparison sets with eight (the owner, 2026-12-18), because the card waited for pictures. The training settings are the same, the random draws of the augmentation are not; a comparison with an older model (`cls_p_all` against `swap`, `core`, `close`, `beside`, the growth sets) therefore has four on one side and eight on the other.

**First verdict (2026-12-18, 16:07; wiki finding 241), `cls_q_all`:** marks 2 and 4 met; 1, 3 and 5 missed. Real photos 81.2% averaged against the base's 69.0% (+12.1, 8 to 18) and version 3.2's 70.4% (+10.7, 5 to 17); fixed rendered tests 93.2% against 91.9%; new test parts +2.6 (follow) and −0.4 (plain), where the base already stood at 93.6 and 95.2%. On the node's chain at 128 px: 54.5 to 66.9% on the wearer and 46 to 149 s on others, against today's model at 67.7% and 29 s. Single runs spread over 22 points on the real photos (base 7). Change 3: blue-topped real strangers let in 4.3% against 2.5%, dark 2.1% against 2.7% (wanted 1.4%). **Not on the drone.** The comparison sets are training.

**Why marks 1, 3 and 5 are missed (2026-12-18, 17:50; wiki finding 243):**

- **Mark 1** was set too high: the base already stood at 93.6 and 95.2% on the two new parts, so +7 could not be reached.
- **Mark 3:** the runs recognise the wearer as often as today's model (58 to 62% of answers against 60%) and let more strangers in. In runs 1, 4 and 5, 54 to 71% of the seconds on strangers are one person in a patterned fleece. The shirt model says "can't tell" there and the node's torso model, trained on version 3.2's stills, answers "target" (80% of crops; wiki D18). Runs 2 and 3 miss for other reasons: run 2 lets in smaller strangers, run 3 is short by 0.8 points and over by 11 s. The chain without the torso model is queued.
- **Mark 5** is missed upwards: the worst single run (57%) equals the base's best.
- For the next version: no stranger in versions 3.2 to 3.7 wears a patterned top that is not blue (wiki C30).

**The comparison sets (2026-12-18, 21:09; wiki finding 247),** averaged models on the real photos: a quarter of the batch 70.1%, half 73.6%, the whole 81.2% (base 69.0%); 3.6.2's plain stills swapped for 3.7's 75.2%; 700 plain 73.2%; follow 70.3% against 71.5% for as many plain; close 65.3% against 68.6%; beside 67.7% against 71.0%. No job but plain shows a gain of its own. From 20:59 the answers come from `tools/audit/fast_answers.py` on the card (the same scores to 0.06 points).

**With the torso classifier trained again (2026-12-18, 22:12; pool `torso2`, wiki finding 248):** mark 3's chain numbers are met by run 3, 68.5% on the wearer and 34 s on others. The mark was missed with the torso classifier it was first run with, and that stands; the rest of mark 3 (video test set 2, the crossings in Gazebo) is not done.

**Mark 3's crossings (2026-12-19, wiki finding 251):** version 3.7's run 3 with the new torso classifier: 6 of 15 runs with over 1 s on the look-alike in another print, today's pair 4; the straight-line follow 12 of 12. Video test set 2: below.

**The last two checks (2026-12-19, wiki finding 260).** Video test set 2 with run 3 as the main classifier and the torso classifier trained on these stills: 3072 of 3120 frames on the wearer, 2 on others (today's pair 2985; today's main classifier with the new torso classifier 3073). Distance from the real crops: 0.82, told apart 97% (3.6: 0.85, 96%; 3.2: 1.06, 98%).

**Closed.** Its main classifier is not on the drone; the torso classifier trained on it is the simulator's default. **The base of the next version** (the owner, 2026-12-19: "Use 3.7 as the base"); wiki plan page `data-version-next`.
