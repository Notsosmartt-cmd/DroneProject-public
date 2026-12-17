---
title: >-
  Data version 3.6: approved by the owner, not built yet
category: projects
tags: [drone, plan, data]
status: current
scored: 2026-12-16
sources:
  - "conversation"
created: 2026-12-11T12:40:00Z
updated: 2026-12-15T21:30:00Z
summary: >-
  A proposed next data version: version 3.5 with its back-view rule replaced, close-range look-alikes, a validation batch drawn for the cut-off, half the stills in the mounted camera\'s tall shape, and the cloth\'s brightness and shading drawn over the real range.
---

# Data version 3.6: approved by the owner, not built yet

**Status:** approved by the owner on 2026-12-15 ("set data version 3.6 as approved"), all nine rows ([[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]). Nothing is built, rendered or registered yet. First proposed 2026-12-11; reworked 2026-12-15 (rows 2 to 4 changed, rows 6 to 9 new). The table goes into the new version's `MANIFEST.md` as "Proposed improvements over version 3.5". The paired stills are shown to the owner before the pilot, and a full batch is rendered only if the pilot wins. Back to the [[projects/drone/drone-project-overview|project hub]].

## Proposed improvements over version 3.5

| # | Change | Expected to improve | Evidence | Judged by |
|---|---|---|---|---|
| 1 | Keep version 3.5's near band (cameras 1.5-4 m), its flown-table places, its body states, its people cut by the frame, its snow and sun weights and its four other prints | nothing new; they cost nothing measurable, and the near band is where the follow flies | [[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]]: no measurable loss from any of them, and the other prints help; [[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]]: at the follow distance a person is about 535 px tall, the size of the real crops, and 37% of version 3.5's wearer crops are over 400 px against 3% of version 3.2's; [[projects/drone/findings/finding-114-close-range-has-been-the-weak|finding 114]] | the distance report: wearer crops at 2-4 m at least a quarter |
| 2 | **Backs labelled at 30 px of readable print, for the wearer and for other people alike**, in place of version 3.5's 80 px rule. The same stills are prepared two more ways as controls: the wearer's backs only, and the older 24-36 px margin | target crops back (178 against 110 in the pilot) and 105 firm "not target" backs that are "can't tell" now; backs accepted on the reference clips 16% -> about 40% | [[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]] (measured by recipe, the wearer's backs only); [[projects/drone/findings/finding-171-changing-the-back-view-rule-affects|finding 171]] (what each rule moves: 68 crops to target and 105 to not target in the pilot's training set; under 4 m, 27 and 22) | targets found at 2% and 5% wrong, area under the curve and backs on the reference clips, all at least the version 3.3 pilot's; the three preparations side by side |
| 3 | **More look-alikes in the same blue with another print, at close range** (2-4 m, all four prints, sides and fronts where the wearer's print is only just readable), in training, validation and test: at least 60 firm other-print crops at 2-4 m in validation and in test | the print look-alike taking a wrong lock (10 of 30 Gazebo runs); accepted 62-87% offline, and still 46.5% on the broad test with the cut-off picked on validation alone | [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]], [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]] (rounds R027b-R030); [[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]] (taking the other prints out raised their acceptance 70% -> 87%); [[projects/drone/findings/finding-180-the-validation-cap-leaves-the-broad|finding 180]] (46.5%; the pilot's test held 5 such crops at 2-4 m) | print look-alike accepted under 10% offline, on the pilot's test and on the broad version 3.2 test; in Gazebo (`mpfb_print` sets) no wrong follow over 1 s in 10 runs |
| 4 | **A validation batch drawn for the cut-off**: at least 60 crops of the wearer, 60 of another print and 60 of the plain cloth, all at 2-4 m, from at least 8 scenes; the cut-off picked on it at 2% wrong accepts | a cut-off that holds on pictures it has not seen. On version 3.5 it ranged 0.43-0.78 between seeds, one scene moved it from 0.62 to 0.81, and the broad test still had 3.9% wrong accepts | [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]]; [[projects/drone/findings/finding-167-the-version-3-5-scoreboard-used-155|finding 167]] (the batch held 155 targets, not 14), [[projects/drone/findings/finding-173-a-validation-only-2-percent-cap|finding 173]], [[projects/drone/findings/finding-180-the-validation-cap-leaves-the-broad|finding 180]] (9 of the 155 were at 2-4 m) | the cut-off's spread over five seeds under 0.05; wrong accepts at or under 2% on both tests in at least 4 of 5 seeds, with the targets found given beside it |
| 5 | The torso pool cut from the new stills as well (no render) | the torso classifier, which makes the lock at 2.5 m, trained on close views of the new version | [[projects/drone/findings/finding-117-with-the-nodes-own-pipeline-the|finding 117]] | video test set 2 with the node's own pipeline: locked on the wearer in every clip, none on the look-alike |
| 6 | **Half the stills in the mounted camera's tall shape** (3:4, 49-55 degrees across), with the cut-off aimed at all four edges; every still tagged, so a recipe can leave them out | people cut by the picture as the drone's camera cuts them. Turned to that shape, 5% and 18% of the wearer's boxes reach a side edge in versions 3.2 and 3.5; as rendered, 0.5% and 7.5% | [[projects/drone/problems/C24-the-stills-are-landscape-the-mounted-cameras|C24]]; [[projects/drone/findings/finding-172-saved-render-framing-underrepresents-the-edges|finding 172]] (the counts; in Gazebo the top and bottom edges cut far more often than the sides); [[projects/drone/findings/finding-174-the-portrait-camera-finished-five-matched|finding 174]] | the video test sets turned to portrait: targets found and wrong accepts at 0-6 m not worse, and better on clips cut at the side; the tagged stills taken out by recipe to read their share |
| 7 | **The cloth's brightness and shading drawn over the real range**: light, exposure and a tone curve with the camera's contrast (the stills use AgX with no look now) so the cloth's brightness spreads over 25-50% (it bunches at 27% now), and folds that shade it (baked first, a short cloth simulation as the comparison) | the cloth as real pictures show it: a third brighter, with one and a half times the light-to-dark inside it. The shirt model called 45 of 69 real target crops target | [[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]]; [[projects/drone/findings/finding-200-in-the-real-crops-the-shirts|finding 200]]; [[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]] (a person's cut-out has 10-11% contrast in the renders, 16% in the real footage); [[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|finding 166]]; [[references/drone-real-footage-blender-review|the Blender comparison page]] | first the paired stills below; then `data/real-footage-review-2026-12-15/cloth_look.py` on the pilot: brightness and light-to-dark inside the real crops' middle half; the labelled real crops (reference only) not worse |
| 8 | **A second person in front of or beside the wearer**: people placed so that somebody else covers over 20% of the wearer's box in about a quarter of the wearer's stills, some of them in look-alike tops; the crops are kept, with a label rule of their own ([[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]]), instead of dropped. Every such crop tagged; at least 60 each of the wearer and of the person beside them in validation and in test | wrong accepts of whoever stands beside the wearer, and the lock at crossings | [[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]: 23% of the wearer's real sightings; by the same box measure 15-18% of the rendered ones, and the most covered are dropped. The person beside the wearer is called target in 7 of 194 real crops (3.6%), people elsewhere in 26 of 3,525 (0.7%). [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]: 30 of 111 crossings had a "not target" drop | wrong accepts beside the wearer at or under 2% on the rendered test; crossings with a drop in the Gazebo sets under 5 in 100; the real crops reported beside them (reference only); the tagged crops taken out by recipe to read their share |
| 9 | **A solid thing in front of the person**: a post, a rail, the edge of a slide and a trunk as props between camera and person, in about 15% of the stills, hiding 10-60% of the body; the wearer and other people alike; every such still tagged | the detector on half-hidden people, and labels that follow what still shows | [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]]; [[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]: an object hides part of the wearer in 10% of real sightings, 15% at the playground, and the detector missed the wearer altogether in 12 playground frames | a fully covered print leaves no print pixel in the mask; people found by the tuned detector on the tagged test stills within 10 points of clear ones; targets found on them within 10 points of clear ones; the tagged stills taken out by recipe |

Every model is also scored on video test set 2 with the node's own pipeline (`tools/score_video_node.sh`) and flown in Gazebo with the print look-alike before it is adopted.

## Before the pilot: paired stills, no pool

Rows 6 to 9 change how a still looks. Each is first shown on a few paired stills: the same body, pose, camera, scene and seed, with only that row's change (rows 1, 2, 4, 5 and 6 of [[projects/drone/plan/synthetic-quality-execution|the synthetic data improvement plan]]). A row whose pair fails its check stays out of the pilot.

- **Row 6:** landscape against portrait with the person the same size; the label of every cut person checked at the classifier's size.
- **Row 7:** the present cloth against the brighter light, and against baked folds; the print's stretch and its contrast against the cloth checked.
- **Row 8:** the wearer alone, then the same still with a second person at a quarter, a half and most of the box; the label of both people's crops checked by eye against the rule in [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]].
- **Row 9:** each prop clear, partly and fully in front; the colour picture and the mask must agree, and full cover must leave no print pixel.

## Alongside, no render

- [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]]: the measured camera look as a training setting, and the video tests scored a second time through it.
- [[projects/drone/problems/D14-the-scoreboard-has-no-real-crops-labelled|D14]]: a scoreboard column for the labelled real crops, now two registered test-only pools ([[projects/drone/findings/finding-204-the-real-footage-is-labelled-4|finding 204]]). Rows 7 to 9 are reported on them.
- A wider draw of the shade of blue was tried and gave no gain ([[projects/drone/findings/finding-170-wide-hue-jitter-did-not-improve|finding 170]], [[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]]); it is not in this version.

## How it is built

[[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]]; each row's own steps are in the Plan section of its problem page.

## What is expected

The figures now, the marks and how sure each is: [[projects/drone/plan/data-version-3-6-expected|what version 3.6 is expected to gain]].

## Left out on purpose

- **Body motion:** a still does not show it; it matters in the video test sets, which do not change between versions. Poses (crouch, bend, sit) are in row 1.
- **Simulated cloth** as a row of its own: it is row 7's comparison for the baked folds.
- A new labelling scheme: the three labels stay.

## Size

A smoke test, the paired stills and a calibration batch, then a pilot (about 650 stills) and its validation batch at the standard sizes (`sim/shirt_render/batch_sizes.py`): about 3-4 hours of rendering on the two NVIDIA processes (measured for version 3.5's pilot and validation batch, 2026-12-10). Row 4's batch draws close views more often and may run longer (an estimate). Row 9 needs its props and row 8 its placing and label rule written first; neither exists yet.
