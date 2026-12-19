---
title: >-
  Finding 262: The real crops by view and pose: nine in ten misses have no heart in view and back views are the largest gap; the labels are right, back views are as hard rendered, and only the number of stills from every side has raised them
category: projects
tags: [drone, finding, audit]
node: finding
id: 262
number: 262
status: recorded
sources:
  - "conversation"
created: 2026-12-19T14:53:16Z
updated: 2026-12-19T14:53:16Z
summary: >-
  729 real crops of the wearer labelled by eye (45% front, 32% side, 21% back, 12% not upright). Version 3.7 finds 95% with the heart in view, 65% without, 60% from behind. Checked on the stills there are: the label rule for back views agrees with the eye, rendered back views are found as rarely (62 to 68%), stills only from behind and a pose job added nothing, the number of stills from every side took back views from 40 to 52 to 60%
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 262: The real crops by view and pose: nine in ten misses have no heart in view and back views are the largest gap; the labels are right, back views are as hard rendered, and only the number of stills from every side has raised them

*2026-12-19, 09:38 to 10:00. The owner: "label the 729 real crops by view and pose", and of the next version: "be certain that you are adding or implementing changes and photos that will contribute to the quality/accuracy of the models we are training rather than adding more variance of photos out of convenience for generalization." Labelled by eye from tiles of 190 px, the rules written first (`sources/downloads/real_2026-12-12/view_pose_RULES.md`, the labels `view_pose.csv` beside it, both in the private list and copied). Test labels only: nothing is trained, picked or tuned on them. A second pass over 160 crops in another order agrees on the view in 146 (front and back never taken for each other), the pose in 158, the heart in 148, the part in 157.*

## What was found

**1. What the real crops show.** Front 329 (45%), side 234 (32%), back 154 (21%), not to be told 12. Upright 644; bent over 43, low 27, on or climbing something 15 (12% not upright). The heart on the chest is in view in 314 (43%). Less than half the body in 148.

**2. Found by the main classifier** (averaged models, 2% of the real others let through):

| Crops | n | 3.2 | 3.6 | 3.7 | Share of 3.7's 160 misses |
|---|---|---|---|---|---|
| the heart in view | 314 | 90% | 91% | **95%** | 10% |
| the heart not in view | 415 | 47% | 44% | **65%** | **90%** |
| front | 329 | 83% | 84% | 90% | 20% |
| side | 234 | 67% | 59% | 76% | 36% |
| **back** | 154 | 30% | 35% | **60%** | **38%** |
| upright | 644 | 68% | 67% | 79% | 83% |
| not upright | 85 | 45% | 44% | 68% | 17% |
| less than half the body | 148 | 46% | 49% | 64% | 33% |
| upright, whole, alone: front / side / back | 154 / 97 / 110 | 96 / 82 / 30% | 94 / 69 / 37% | **97 / 88 / 60%** | 3 / 7 / 27% |

- **Where the heart shows, the work is done:** 95%, and 97% for an upright wearer alone from the front. More stills of that kind can add nothing.
- **Version 3.7's gain is the views without the heart:** back views from 30 to 60%.
- **Back views are still the largest single gap:** an upright wearer alone, seen from behind, is found in 60% and is 27% of all misses. By size 48% under 150 px, 54% at 150 to 400, 69% over 400.
- Poses are a smaller one (85 crops, 17% of the misses). Somebody else in the box is none by itself (77% against 79%).

**3. Training holds the views in the real proportion.** Of the wearer's target crops in version 3.7's set 45% are front, 36% side, 19% back; real 45, 32, 21%. Of 793 rendered back views 368 (46%) are labelled "can't tell".

**4. Those labels are right** (a check by eye, blind to the label: 120 rendered back views, 24 from each range of readable print, by the rule the real crops were labelled with):

| Readable print at 128 px | under 10 | 10 to 20 | 20 to 30 | 30 to 45 | over 45 |
|---|---|---|---|---|---|
| the rule's label | can't tell | can't tell | can't tell | target | target |
| lettering clearly in view, of 24 | 0 | 3 | 6 | 15 | 19 |

Of the 72 the rule calls "can't tell" the lettering is clear in 9; the rule's line at 30 px is where the eye is at one in two. Calling more back views target would teach the print where there is none to see.

**5. Back views are as hard rendered as real.** The wearer's rendered crops labelled target in the fixed tests, version 3.7 averaged: front 94 to 100%, side 91 to 100%, **back 62% (version 3.2's test, 35 crops) and 68% (version 3.3's, 21)**, 96% in version 3.1's (28). Real: 90, 76, 60%. So the rendered back views stand for the real ones, and the two fixed tests' back views measure this gap without a real photo.

**6. What raised which view** (every comparison set counted by these labels; averaged models, single runs differ by 5 points and more):

| Set, added to versions 3.2 and 3.6.2 | front | side | back | not upright |
|---|---|---|---|---|
| nothing (version 3.6) | 84 | 59 | 35 | 44 |
| a quarter of version 3.7 | 84 | 62 | 40 | 42 |
| half | 85 | 65 | 52 | 51 |
| all of it | 90 | 76 | **60** | **68** |
| the 700 plain stills from every side alone | 86 | 65 | 45 | 52 |
| the follow job: 312 stills, **every one from behind** | 83 | 63 | 37 | 50 |
| as many plain stills (its control) | 85 | 63 | 39 | 48 |
| the beside job / its control | 82 / 86 | 57 / 63 | 32 / 38 | 41 / 46 |
| the close job / its control | 82 / 85 | 54 / 59 | 28 / 35 | 40 / 50 |

- **The number of stills is what moved the back views:** 40, 52, 60% with a quarter, half and all, not levelled off; the side views 62, 65, 76%; the poses 42, 51, 68%.
- **Stills only from behind add nothing over the same number from every side:** 37 against 39% on the real back views.
- **A job for poses added nothing to the poses:** version 3.6's pose job alone 42% on the 85 real crops not upright against 41% without it (single runs); its back job 27 against 24% on back views; its cover job none.

**7. The torso classifiers on the real back views** (people 200 px and taller: 131 back views, 1,479 strangers; the torso crop alone, five runs):

| | Old | New |
|---|---|---|
| answers "target": strangers | 29% | **5%** |
| answers "target": the wearer's back | 53% | 33% |
| the back found at 5% of strangers let through | 6% | **35%** |
| at 10% | 13% | **55%** |

The new torso classifier's 3 points less on the real photos ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]) are all back views: with today's main classifier the pair calls 42% of them target, with the old one 54%. The old one got there by saying yes to three strangers in ten; at equal strictness the new one finds the back five times as often. In the simulator it says target on 99% of back views ([[projects/drone/findings/finding-251-in-the-simulated-follow-the-new|finding 251]]): the simulated figure's back is far easier than the real one or the rendered stills'.

## What this does not show

- One wearer, one shirt, two days, a phone; the 154 back views come from some 60 stretches of video.
- The growth sets grow in number and in kinds at once; the controls say the kinds add nothing of their own, not that number alone would go on helping.
- One pair of eyes for both checks.
- Whether the lock suffers from the back views: on the real clips the pair with the new torso classifier is on the wearer 68.3% of the time against 67.7%.

## Record

`python tools/audit/real_view_pose.py --pair` (`tools/audit/results/2026-12-19/real_view_pose.txt`), `python tools/audit/real_view_sets.py` (`real_view_sets.txt` there), the check by eye `rendered_back_by_eye.txt` there. The sheets of real crops looked at are not kept.

## Leads to

[[projects/drone/plan/data-version-next|The next version]]: each row with its counted gap and its test, and the rows these counts took out.
