# Version 3.7: the wearer from every side, the follow's own view, strangers dressed as real ones

Approved by the owner on 2026-12-18: six changes, without the even-sizes row (its test before any render failed, wiki finding 236). The plan: wiki page `data-version-3-7`. Its stills are added to versions 3.2 and 3.6.2 in training; nothing of those is replaced.

## Proposed improvements over version 3.6 (as rendered again, 3.6.2)

| # (plan row) | Change | Expected to improve | Evidence | Judged by | Result |
|---|---|---|---|---|---|
| 1 (row 1) | Plain stills show the wearer from every side, about a third from behind (job `plain`) | the real photos; no lesson that a blue top from behind is never the wearer | findings 225 and 231: no wearer from behind in 3.6.2's plain stills; back stills added won back +5.0 (1 to 9) on the averaged models | `core` against base + the same number of 3.6.2's plain stills: real photos at least +5, fixed tests no loss | |
| 2 (row 2) | A job for the follow's own view: 1.5-3.5 m, the camera 1.5-2.6 m up looking down 15-35 degrees, the wearer walking away (job `follow`) | the lock while the drone follows 2.5 m behind | finding 224: 1 such crop in 1,425, none with a firm label | its own test part at least +7 against the same number of plain stills; in Gazebo no drop of the lock while the wearer walks straight on | |
| 3 (row 4) | Strangers in the tops real ones wear: about half dark, few blue; no look-alike of the base taken out | wrong accepts of ordinary people | finding 224: blue 42% of rendered strangers, 3% of real; dark 18% against 44%. Finding 231: 6.4% of real strangers over the cut-off against 0.9% | wrong accepts on the real crops by top: dark no worse than 1.4%, blue no worse than version 3.6's | |
| 4 (row 5) | 350 more close stills | the print's detail | finding 225: 69.1% on the real photos against 60.8% for as many plain stills | real photos and its test part not lower with 600 close stills than with 250 | |
| 5 (row 6) | 280 more beside stills | whoever stands beside the wearer | finding 225: 68.0% against 60.8% | as change 4 | |
| 6 (row 7) | The cloth as bright and as shaded as the real one; look-alikes of the same cloth alike | the strongest sign of a real miss | finding 227: found 72 / 67 / 62% by thirds of cloth brightness; finding 232 | cloth brightness and shade of the new wearer crops inside the real crops' middle half (31-51% and 16-39%) at the median, `tools/audit/version_mix.py` | |
| 7 (row 8) | A test of at least 150 firm targets for each of the two new jobs, rendered once | results that decide | 3.6.2's jobs had 65 to 102 | the count, before any training | |

## Not in this version

- The sizes spread evenly (plan row 3, C27) and the shade of blue (C14): dropped, both failed their tests.
- Brightening the cloth in training (finding 233): not taken up; unproven on the node's chain, where it ran only with shifted answers.
- Trees, snow and far front views (C17, C18, C11): a later version.
- The look-alike with another print at close range (C22): its Gazebo test comes first (L13).
- Real pictures in training, or used to work out the model's inner averages: left out; the owner has not allowed either.

## Pass marks (written 2026-12-18, before any training)

Rules and ranges: `sim/shirt_render/compare_rules.json`, with the real photos able to block (the owner, 2026-12-18). Five runs each; versions and jobs are compared on averaged models, with the single runs beside them.

1. **The version** (`all` against `base`): no loss of 3 points or more with the range clear of zero on the fixed rendered tests, none on 3.6.2's module test, and each new test part at least +7 with the range clear of zero.
2. **The real photos can block it** (the owner, 2026-12-18: "Yes, let it block"): a clear loss (the whole 95% range below zero) stops the version; the real photos never pass, pick or tune anything. Checked for `all` against `base`, and against version 3.2 (`cls_v3.2_a_192`; averaged `cls_v3.2_a_soup4_192`, 70.4%). Read on the single runs and on the averaged models; a clear loss on either blocks. Version 3.6 is why: −6.9 (−14 to −1) on its single runs, but −1.4 (−7 to 4) averaged, and a single run is what flies. `tools/audit/compare_versions.py` prints it as REAL PHOTOS.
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
