---
title: >-
  Finding 213: Nothing of version 3.2 was deleted, but later versions changed its balance
category: projects
tags: [drone, finding, audit]
node: finding
id: 213
number: 213
status: recorded
sources:
  - "sim/shirt_render/env_render.py"
  - "sim/shirt_render/recipes/ (cls_v3.2_a_under11, cls_v3.6_pilot1_*, cls_v3.2_a_plus_v3.6)"
  - "conversation: the owner, 2026-12-16: why was version 3.2 so good, and was anything of it dropped?"
created: 2026-12-16T05:13:30Z
updated: 2026-12-16T05:13:30Z
summary: >-
  Nothing of version 3.2 was deleted, but later versions changed its balance
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 213: Nothing of version 3.2 was deleted, but later versions changed its balance

*Read 2026-12-16, 00:10-00:30 EST, from the generator, the label rules and the crops of versions 3.2, 3.3, 3.5 and 3.6.*

## What was found

**Was anything dropped?** No option was. Each version's switch turns on the one before it (`--v36` sets `--v35`, and so on down to `--v32`), and the label scheme is the same. What went is the balance of the pictures: each new group took its share from the plain ones.

| Training crops of the wearer with a firm "target" label | 3.2 (full) | 3.3 | 3.5 | 3.6 |
|---|---|---|---|---|
| Crops | 431 | 179 | 110 | 139 |
| Share of all the wearer's people that get a firm label | 54% | 60% | 33% | 51% |
| Front / side / back | 51 / 39 / 11% | 46 / 36 / 18% | 52 / 43 / 5% | 39 / 27 / 35% |
| Nearer than 4 m | 0 | 0 | 9% | 19% |
| 11 m and over | 58% | 72% | 58% | 27% |
| Upright (walk, turn, stand) | 100% | 76% | 77% | 71% |
| Wearing or carrying nothing | 100% | 68% | 66% | 65% |
| Camera height, middle | 5.7 m | 5.6 m | 5.2 m | 3.6 m |

| "Not target" crops | 3.2 | 3.3 | 3.5 | 3.6 |
|---|---|---|---|---|
| People in other colours | 50% | 48% | 45% | 36% |
| The same cloth, plain | 17% | 20% | 17% | 24% |
| Another print | 7% | 8% | 11% | 18% |

**How much variation there is for each clear example.** "Plain" is a wearer standing, walking or turning, nothing worn, seen from the front or side, nothing in front and nobody placed beside. "Kinds" multiplies the effective number of scenes, weathers, poses, worn things, views, distance bands, picture shapes, looks and covers (e to the power of each one's entropy); it takes them as independent, so read it as a scale, not a count.

| Training targets | 3.2 full | 3.2 cut to 422 stills | 3.3 | 3.5 | 3.6 |
|---|---|---|---|---|---|
| Crops | 431 | 208 | 179 | 110 | 139 |
| Plain ones | 385 (89%) | 187 (90%) | 71 (40%) | 59 (54%) | 31 (22%) |
| Kinds, about | 470 | 450 | 3,600 | 4,800 | 70,000 |

At the same number of stills version 3.6 has a sixth of version 3.2's plain examples and some 150 times the kinds.

**Settings that replaced one of version 3.2's** (not added beside it):

- the mix of look-alikes (`--roles v35` in place of `v32`), from version 3.5;
- half the camera places from a table of flown places in place of the even grid (version 3.5);
- the brightness range, 0.32-0.48 to 0.38-0.55, and the contrast in half the stills (version 3.6);
- half the stills tall in place of all wide (version 3.6);
- the lettering on the sleeves, made as long as on the real shirt, from version 3.3. The rendered tests of versions 3.1 and 3.2 still have the short lettering.

**Why the training sets did not grow with the variation** (asked by the owner, 2026-12-16)

1. *The process held them at pilot size.* A new version gets about 600 stills and earns about 2,000 only by winning its pilot (the standard of 2026-12-09). Versions 3.5 and 3.6 lost theirs; version 3.3 tied, and its full batch had been stopped at 512 of 2,160 stills on 2026-12-09.
2. *The pilot's size was never tied to how much a version adds.* 600 stills was a choice of render time (about 1.2 h). Versions 3.5 and 3.6 bundled 13 and 9 changes into the same 600 to 650. That was the agent's design fault, not seen before the render.
3. *Each version started again from nothing.* The recipes trained on the new version's stills alone, although versions 3.2 to 3.6 share one label scheme and may be trained together.
4. *Less of each batch became clear examples.* Of the wearers in the training stills, 54% got a firm "target" label in version 3.2, 60% in 3.3, 33% in 3.5 and 51% in 3.6.

| | 3.2 | 3.3 | 3.5 | 3.6 |
|---|---|---|---|---|
| Rendered | 1,680 | 600 | 650 | 650 |
| In the training split | 1,079 | 405 | 449 | 450 |
| With a usable crop | 949 | 359 | 416 | 422 |
| Wearers in them | 803 | 299 | 331 | 275 |
| Firm target crops | 431 | 179 | 110 | 139 |

Taken together it is a trap: more variation makes a small pilot lose, and a lost pilot keeps the set small. The pilot measured "new ideas at a small size" against "simple at the same size", not whether the ideas help once there is enough data.

**Why version 3.2 does well, as far as shown so far**

1. *Its size*, for the full batch: at 422 stills it finds 78% against 84% ([[projects/drone/findings/finding-212-version-3-6s-pilot-fails-its-pass|finding 212]]).
2. *Its simplicity* ^[inferred]: upright people with nothing worn, mostly from the front, with the print in full view. A pilot of about 400 stills then holds many clear examples of the one thing to learn. Later versions spread the same number of stills over poses, worn things, places, covered people and near views.
3. *The tests are like it*: two of the three rendered tests come from versions 3.1 and 3.2. This helps it on the renders, not on the real photos, where it is level with the best too ([[projects/drone/findings/finding-209-the-old-rendered-tests-and-the|finding 209]], [[projects/drone/findings/finding-211-at-equal-size-version-3-2-ties|finding 211]]).

## Tests of the suspects

Cut from stills already rendered, five runs each (`tools/chain_why32.sh`).

*Finished 2026-12-16, 10:53.* Each line compares two training sets by the wearer's crops found when 2% of other people's are accepted; in brackets the range the change can be trusted to. "Module test" is version 3.6.2's own test stills (back, beside, close, covered, posed).

| Suspect | Compared | Fixed rendered tests | Real photos | Module test |
|---|---|---|---|---|
| Far people left out | 3.2 at 422 stills, against the same with the wearer under 11 m only | **77.5 to 69.8: -7.7 (-13 to -1), worse** | -1.2 (-9 to 6) | -1.4 (-9 to 6) |
| Too many back views | 3.6's pilot, against it without them | 0.0 (-6 to 7) | -6.4 (-14 to 1) | backs **-26.8** (-38 to -14) |
| Tall pictures | 3.6's pilot, wide only against tall only | -1.7 (-10 to 6) | +2.6 (-4 to 10) | -0.7 (-8 to 8) |
| The new brightness and contrast | old look only against new look only | -2.1 (-9 to 5) | +5.5 (-4 to 14) | +1.6 (-5 to 8) |
| Version 3.6's stills are bad in themselves | 3.2 full, against 3.2 full with 3.6 added | +2.6 (-0 to 6) | +4.1 (-4 to 12) | **+12.5** (6 to 21) |
| The same at equal size (844 stills) | all 3.2, against half 3.2 and half 3.6 | +0.4 (-8 to 8) | -1.7 (-8 to 6) | **+10.2** (2 to 18) |

- **One suspect is shown: far people.** Version 3.6 has half of 3.2's share of them (27% against 58% at 11 m and over), and leaving them out of 3.2 costs 8 points. Two thirds of the judge's wearers stand at 11 m or farther.
- **The back views, the tall pictures and the new look are not to blame**, as far as five runs can tell. The back views earn their place: without them the model finds 13% of backs instead of 40%.
- **Version 3.6's stills are not bad. On their own they were too few and too thin.** Mixed with version 3.2's, at the same number of stills, they lose nothing on the old tests and find 10 points more of the hard cases. So the pilot of 3.6 alone was the wrong test of it ([[projects/drone/findings/finding-212-version-3-6s-pilot-fails-its-pass|finding 212]]).
- **Watch the wrong accepts on real photos:** with the cut-off each model picks for itself, 3.2 with 3.6 added accepts 6.2% of other people there against 3.4%.

## Leads to

[[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]].
