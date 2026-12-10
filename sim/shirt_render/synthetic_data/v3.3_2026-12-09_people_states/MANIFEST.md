# Version 3.3: people states and worn things (`v3.3_2026-12-09_people_states`)

Built 2026-12-09 from the data plan (vision track of `docs/STAGED_PLAN.md`, steps 6, 7 and 8). Rendered with `env_render.py --v33`, which is
`--v32` plus the changes below; each is recorded per batch in `frames/<scene>/meta.json` ("v33") and per person ("kind", "worn").

## What changed from version 3.2
- **People (step 7):** a quarter of people in a body state the motion library lacks (`poses.py`: crouched, bending, sitting on the ground,
  kneeling); about a third wear or carry something (`accessories.py`: cap, beanie, backpack, bag on a strap across the chest, bag in one hand),
  counted as that person in the identification pass so it hides print in the label as in the picture; the cast's body shapes drawn per process.
- **The shirt (step 6):** sleeve lettering spread from the shoulder joint to the sleeve's end (`people.SLEEVE_UV = "aligned"`), which puts its
  length and place within 1% of the flat-lay photos (`shirt_lettering.py`); the sleeve widens from the shoulder joint and has no extra
  narrowing at the cuff (outline overlap 0.879 to 0.885; the rest needs the drop-shoulder seam moved).
- **Places (step 8):** `street` (training) and `street_test` (test only) on a flat grass verge with road, kerb, pavement and lamp posts;
  `woodland_test` (test only) with Summer Garden trees (`env_compose_v33.py`). Woodland trees are scaled to their spacing.
- **Camera search:** a mesh repeated up to 5,000 times stands in as a stack of boxes by height, so the search sees between trunks.

## Proposed improvements over version 3.2
Written 2026-12-09, after the generator was built and before any scored batch (the rule to write this first came the same day). Judged over five seeds at 192 px against version 3.2's five (`results/2026-12-09/scoreboard_v32_192.txt`): on version 3.2's test split, on this version's test split, and on the video test. The pilot (batch `pilot1`, about 600 stills) is judged against version 3.2 cut to the same size (`cls_v3.2_a_share_192`): on version 3.2's test, accuracy 79.1% (77.5-80.1), targets found 83.7% (79.1-88.2), wrong accepts 8.6% (5.7-12.3), target backs called "not target" 24 (21-31), other-print look-alike accepted 34.9%.

| Change | Expected to improve | Evidence | Judged by | Result |
|---|---|---|---|---|
| Sleeve lettering runs the sleeve's length | fewer target backs and sides called "not target"; closer to the real shirt | measured: lettering 0.80-0.82 of its length on the flat-lay photos (audit finding 51); calib back views read 36 against 24 px | target backs called "not target" on version 3.2's test (19 of 93 at 192 px) | pilot: worse, not better: target backs given the top label "not target" 37 (28-49) against 24 (21-31) for version 3.2 at the same size on version 3.2's test; 11 against 5 on the pilot's own test |
| Validation batch from runs of its own | a steadier threshold, less spread between seeds in wrong accepts | measured: threshold 0.01-0.28 on 48 validation targets; plain same cloth accepted 0.8-17.9% (finding 59) | seed spread of the threshold and of wrong accepts | not rendered; the pilot shows the need: thresholds 0.11-0.78 on 25 validation targets |
| Woodland at 3 and 5 m spacing renders | training views among close trunks | version 3.2 batch `a` rendered only the 8 m layout (finding 55) | targets found in `woodland_test` | renders (pilot: 50 woodland and 25 test-woodland stills, none without a grid cell); not scored by place |
| Crouch, bend, sit, kneel | hiding or still people are found and judged | assumption: no earlier version or test has these poses | this version's test split, by state (30 test targets a state) | pilot: 3-7 test targets a state, too few to read |
| Cap, beanie, backpack, strap, bag | the model copes with print partly covered | assumption; the strap hides 10% of the visible print in the label | this version's test split, by worn thing | pilot: targets found 76.2% with something worn against 75.3% with nothing (32 and 59 test targets): no cost seen |
| Body shapes drawn per run | less reliance on ten fixed bodies | assumption | no test isolates it | not separable |
| Street, test street, test woodland | more kinds of place; a held-out forest test | plan step 8: three test places existed | scores on `street_test` and `woodland_test` | render; not scored by place in the pilot |
| Every training-place still in train | about 10% more training targets | arithmetic | training target count | not used in the pilot (it keeps every tenth still for validation) |

### Known problems this version does not address, and where each goes
| Problem | Why not here | Where it is fixed |
|---|---|---|
| Plain same-cloth look-alike accepted 11-12% (limit 2%) | from the side at 20-30 m the sleeve lettering is a few pixels; no change to the stills adds pixels | the classifier's input: 192 px is trained and better on most measures (finding 59); roadmap step 3 puts it in the node, with a crop that shows more of the torso |
| Wrong accepts 6-7% overall (limit 2%) | partly addressed here by the validation batch (a steadier threshold); the rest is the look-alike above | this version's `val` batch, then step 3 |
| No viewpoint cell has 30 target crops | a size question, not a generator change | the coverage size, once a version has won its pilot (`docs/DATA_POOLS.md`, render sizes) |
| Sleeve outline overlap 0.885 (exit 0.9) | moving the seam was tested after this version and made it worse | no shape change: the six photographed sleeves agree with each other at 0.827-0.901 on the same score (audit findings 73 and 74); step 6's exit is the owner's call |
| Heads tipped back about 20 degrees in every posed person (audit finding 66) | found while this version's pilot was rendering; the same fault is in version 3.2, so the two stay comparable | candidate 1 in `docs/DATA_POOLS.md` (version 3.4, which carried it, is on hold) |
| Label audit flags 6.7% of crops (spec under 1%) | diagnosed after this version: far, small and back-view crops (finding 72) | candidates 2 and 4 in `docs/DATA_POOLS.md` |

Risk in this version: the poses, worn things and body shapes spread the same number of stills over more variety and may cost a little on version 3.2's test.

### Pilot result (2026-12-09)
Five seeds at 192 px against version 3.2 cut to the same size. At the thresholds each recipe picked the pilot looks safer and finds fewer targets, but that is the threshold (0.43 against 0.09). With the threshold set to the same wrong-accept share the two are level (targets found at 2% wrong accepts: 67.5 against 67.0% on version 3.2's test, 84.3 against 83.2% on 3.1's, 65.1 against 62.4% on the pilot's own). Target backs given the top label "not target" rose. The pilot did not win by a lot, so under the render-size rule this version does not get a full batch as it stands (audit finding 69).

## Checks before the first batch
- Smoke test, two stills in each of 13 places (`v33_smoke.sh`, 2026-12-09): all render, no failed grid cells except one in `woodland_test`;
  woodland at 3 and 5 m spacing renders (version 3.2 batch `a` rendered none).
- `check_id_pass.py` passes with the version 3.3 shirt.

## Batches
| Batch | Purpose | Places | Stills |
|---|---|---|---|
| `calib` | check the label rule; test only | Pine Ridge 30, City 30, yard 20, woodland 25, street 25, test street 15, test woodland 15 | 160, rendered 2026-12-09 08:17-08:42; every still from a grid cell |
| `a` | training and test | planned 2,160 stills; **stopped at 512 at the owner's request, 2026-12-09 10:01**: Grass and trees 150, Grassland 150 (train), Winter Forest 120, Summer Garden 92 (test); no City, Pine Ridge, yard, woodland, street or the other test places, so it is not a pilot and nothing is trained from it as it stands | 512 of 2,160 (the queue skips stills already rendered if it is resumed) |
| `pilot1` | pilot (standard size): does the version help, by a lot? | 13 places at the pilot mix | 600, rendered 2026-12-09 10:26-14:40 with pauses; 370 on the AMD card (75 with HIP-RT), 230 on the RTX card |
| `val` | validation from runs of its own (`--split-all val`) | training places | to render after `a` |

In `calib` people took crouch 32, bend 34, sit 26, kneel 34 times (of 532 posed); worn: cap 63, beanie 29, backpack 52, strap 59, bag in hand 55.

## Label rule
Version 3.2's, unchanged (`pool.json`). In `calib` the target's back views read higher than in version 3.2 (median 36 against 24 px at 128 px), because the sleeve lettering now runs the length of the sleeve; the look-alikes' would-be print moved the same way (30 against 23), so the rule still labels both alike for the same view.
