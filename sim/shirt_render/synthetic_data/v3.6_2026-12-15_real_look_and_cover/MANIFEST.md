# Version 3.6: the real shirt's look, people beside the wearer, things in front

Approved by the owner on 2026-12-15, all nine rows. Generator: `env_render.py --v36`. Label rule: `pool.json`. Wiki: `wiki/projects/drone/plan/data-version-3-6.md` (the proposal), `data-version-3-6-build.md` (the order of work), `data-version-3-6-expected.md` (what is expected).

## Proposed improvements over version 3.5

| # | Change | Expected to improve | Evidence | Judged by |
|---|---|---|---|---|
| 1 | Keep version 3.5's near band (cameras 1.5-4 m), its flown-table places, its body states, its people cut by the frame, its snow and sun weights and its four other prints | nothing new; they cost nothing measurable, and the near band is where the follow flies | finding 118: no measurable loss from any of them, and the other prints help; finding 203: at the follow distance a person is about 535 px tall, the size of the real crops, and 37% of version 3.5's wearer crops are over 400 px against 3% of version 3.2's; finding 114 | the distance report: wearer crops at 2-4 m at least a quarter |
| 2 | **Backs labelled at 30 px of readable print, for the wearer and for other people alike**, in place of version 3.5's 80 px rule. The same stills are prepared two more ways as controls: the wearer's backs only, and the older 24-36 px margin | target crops back (178 against 110 in the pilot) and 105 firm "not target" backs that are "can't tell" now; backs accepted on the reference clips 16% -> about 40% | finding 118 (measured by recipe, the wearer's backs only); finding 171 (what each rule moves: 68 crops to target and 105 to not target in the pilot's training set; under 4 m, 27 and 22) | targets found at 2% and 5% wrong, area under the curve and backs on the reference clips, all at least the version 3.3 pilot's; the three preparations side by side |
| 3 | **More look-alikes in the same blue with another print, at close range** (2-4 m, all four prints, sides and fronts where the wearer's print is only just readable), in training, validation and test: at least 60 firm other-print crops at 2-4 m in validation and in test | the print look-alike taking a wrong lock (10 of 30 Gazebo runs); accepted 62-87% offline, and still 46.5% on the broad test with the cut-off picked on validation alone | C22, L13 (rounds R027b-R030); finding 118 (taking the other prints out raised their acceptance 70% -> 87%); finding 180 (46.5%; the pilot's test held 5 such crops at 2-4 m) | print look-alike accepted under 10% offline, on the pilot's test and on the broad version 3.2 test; in Gazebo (`mpfb_print` sets) no wrong follow over 1 s in 10 runs |
| 4 | **A validation batch drawn for the cut-off**: at least 60 crops of the wearer, 60 of another print and 60 of the plain cloth, all at 2-4 m, from at least 8 scenes; the cut-off picked on it at 2% wrong accepts | a cut-off that holds on pictures it has not seen. On version 3.5 it ranged 0.43-0.78 between seeds, one scene moved it from 0.62 to 0.81, and the broad test still had 3.9% wrong accepts | C3; finding 167 (the batch held 155 targets, not 14), finding 173, finding 180 (9 of the 155 were at 2-4 m) | the cut-off's spread over five seeds under 0.05; wrong accepts at or under 2% on both tests in at least 4 of 5 seeds, with the targets found given beside it |
| 5 | The torso pool cut from the new stills as well (no render) | the torso classifier, which makes the lock at 2.5 m, trained on close views of the new version | finding 117 | video test set 2 with the node's own pipeline: locked on the wearer in every clip, none on the look-alike |
| 6 | **Half the stills in the mounted camera's tall shape** (3:4, 49-55 degrees across), with the cut-off aimed at all four edges; every still tagged, so a recipe can leave them out | people cut by the picture as the drone's camera cuts them. Turned to that shape, 5% and 18% of the wearer's boxes reach a side edge in versions 3.2 and 3.5; as rendered, 0.5% and 7.5% | C24; finding 172 (the counts; in Gazebo the top and bottom edges cut far more often than the sides); finding 174 | the video test sets turned to portrait: targets found and wrong accepts at 0-6 m not worse, and better on clips cut at the side; the tagged stills taken out by recipe to read their share |
| 7 | **The cloth's brightness and shading drawn over the real range**: light, exposure and a tone curve with the camera's contrast (the stills use AgX with no look now) so the cloth's brightness spreads over 25-50% (it bunches at 27% now), and folds that shade it (baked first, a short cloth simulation as the comparison) | the cloth as real pictures show it: a third brighter, with one and a half times the light-to-dark inside it. The shirt model called 45 of 69 real target crops target | C25; finding 200; finding 203 (a person's cut-out has 10-11% contrast in the renders, 16% in the real footage); finding 166; the Blender comparison page | first the paired stills below; then `data/real-footage-review-2026-12-15/cloth_look.py` on the pilot: brightness and light-to-dark inside the real crops' middle half; the labelled real crops (reference only) not worse |
| 8 | **A second person in front of or beside the wearer**: people placed so that somebody else covers over 20% of the wearer's box in about a quarter of the wearer's stills, some of them in look-alike tops; the crops are kept, with a label rule of their own (C10), instead of dropped. Every such crop tagged; at least 60 each of the wearer and of the person beside them in validation and in test | wrong accepts of whoever stands beside the wearer, and the lock at crossings | finding 205: 23% of the wearer's real sightings; by the same box measure 15-18% of the rendered ones, and the most covered are dropped. The person beside the wearer is called target in 7 of 194 real crops (3.6%), people elsewhere in 26 of 3,525 (0.7%). finding 79: 30 of 111 crossings had a "not target" drop | wrong accepts beside the wearer at or under 2% on the rendered test; crossings with a drop in the Gazebo sets under 5 in 100; the real crops reported beside them (reference only); the tagged crops taken out by recipe to read their share |
| 9 | **A solid thing in front of the person**: a post, a rail, the edge of a slide and a trunk as props between camera and person, in about 15% of the stills, hiding 10-60% of the body; the wearer and other people alike; every such still tagged | the detector on half-hidden people, and labels that follow what still shows | C19; finding 205: an object hides part of the wearer in 10% of real sightings, 15% at the playground, and the detector missed the wearer altogether in 12 playground frames | a fully covered print leaves no print pixel in the mask; people found by the tuned detector on the tagged test stills within 10 points of clear ones; targets found on them within 10 points of clear ones; the tagged stills taken out by recipe |

## Pass mark (written 2026-12-15, before any training on this version)

The rules are `sim/shirt_render/compare_rules.json`, agreed by the owner; the tool is `tools/audit/compare_versions.py`.

- **Against:** `cls_v3.3_pilot1_192`, the best pilot so far, and `cls_v3.5_pilot1_192`, the version before. Five training runs each.
- **Judge:** the fixed rendered tests together (versions 3.1, 3.2 and 3.3): the share of the wearer's crops found when 2% of other people's are accepted.
- **Passes** if the change against version 3.3's pilot is at least +7 points and its 95% range leaves out zero. Under that: "not proven". 3 points or more without getting there: ten runs a side before anything is said. At -7 or worse with the range clear of zero: failed.
- Kept unchanged by the owner on 2026-12-15, after finding 209 showed that the rendered tests and the real photos can disagree about one model.
- **Beside it, never deciding:** the two real pools; version 3.6's own test and close-up test, for its new situations (tall pictures, somebody beside, covered).
- The recipes with one row taken out are read the same way: they can show a row that matters a lot, not rank small ones.
- A small gain (3 points) is claimed only from a full batch of about 2,000 stills with ten runs a side (`--full`).

## Results

### Rendered 2026-12-15

No separate smoke test: the calibration batch covers all 13 places and took its part. Labels of both batches looked at by eye on one sheet each.

| | calib | pilot1 | version 3.5's pilot1 |
|---|---|---|---|
| Stills | 168 | 650 | |
| Training crops: target / not target / can't tell | test only | 139 / 738 / 315 | 110 / 578 / 470 |
| Validation split of the batch | | 21 / 88 / 31 | 14 / 84 / 56 |
| Test split | 47 / 287 / 102 (all splits) | 52 / 254 / 83 | 46 / 198 / 165 |
| Tall stills | | 321 of 650 | 0 |
| Somebody placed beside the wearer | 22 of 98 wearer stills | 108 of 403 (27%) | |
| A thing in front of somebody | 50 | 176 (27%; planned about 15%) | |

- **Row 1, missed:** 27 of the 139 training targets (19%) are at 2-4 m; the plan says at least a quarter. Raise the near share before a full batch.
- **Row 2:** 48 training targets are back views. At 30 px of print the wearer's back and the plain cloth's back look much alike on the sheet, so the two controls matter.
- **Row 7:** cloth brightness in the calibration crops 38% (real 43%, version 3.5 27%), saturation 51% (real 57%), light to dark 19 (real 27).

### Trained and compared 2026-12-15/16: **failed the pass mark**

-19 points (-26 to -12) against version 3.3's pilot on the fixed rendered tests; -20 against version 3.2 cut to the same 422 stills; +12 (6 to 19) against version 3.5's pilot on the real photos. None of rows 2, 6, 8 and 9 explains it when taken out. No full batch. Details: wiki finding 212. Not done: row 5 (torso crops), the video test set, row 2's second control (the older 24-36 px margin).

Validation batch: 600 stills, 160 targets; 38 of them at 2-4 m (60 wanted). Near test: 144 stills, 11 firm targets at 2-4 m (60 wanted): too few to use.
