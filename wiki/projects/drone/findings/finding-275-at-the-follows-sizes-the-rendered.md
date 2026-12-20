---
title: >-
  Finding 275: At the follow's sizes the rendered tests refuse the wearer's back in 1 to 7% of crops, the real photos in 17 to 32%
category: projects
tags: [drone, finding, audit]
node: finding
id: 275
number: 275
status: recorded
sources:
  - "conversation"
created: 2026-12-20T16:43:10Z
updated: 2026-12-20T18:56:10Z
summary: >-
  From 200 px up the wearer's back is answered "not target" on 1 to 7% of rendered test crops and on 17 to 32% of the real ones, by today's main classifier and by version 3.7 alike; rendered back views fail only when small. The rendered tests cannot see the refusals that break the follow, and the cause is not known
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 275: At the follow's sizes the rendered tests refuse the wearer's back in 1 to 7% of crops, the real photos in 17 to 32%

*2026-12-20, 11:24 to 11:27. From the owner's review of version 3.7. A refusal ("not target") of the wearer from behind is what breaks the follow; "can't tell" costs nothing ([[projects/drone/findings/finding-266-with-the-shirt-answered-as-on|finding 266]]). Counted here: where the back is refused, rendered against real. Top answers at the drone's 128 px, the main classifier alone. Test labels only; nothing is picked or tuned.*

## What was found

Rendered: every crop of the wearer seen from behind (120 degrees and more) in the test batches of versions 3.6.2 and 3.7, 493 crops, whatever its label. Real: the 154 crops labelled back view ([[projects/drone/findings/finding-262-the-real-crops-by-view-and|finding 262]]).

**The wearer's back answered "not target":**

| Size of the crop | Rendered: today's | 3.7, one run | 3.7, five averaged | Real: today's | 3.7, one run | 3.7, five averaged |
|---|---|---|---|---|---|---|
| under 100 px | 32% of 72 | 21% | 17% | (2 crops) | | |
| 100 to 200 px | 11% of 99 | 7% | 6% | 43% of 21 | 38% | 24% |
| **200 to 550 px** | **7% of 92** | **5%** | **4%** | **21% of 84** | **32%** | **17%** |
| **larger** | **6% of 230** | **3%** | **1%** | **28% of 47** | **21%** | **19%** |

(today's: version 3.2, run 1; one run: version 3.7's run 3 with its last 4 epochs averaged.)

1. **Rendered back views are refused only when small; real ones at every size.** The follow sees the wearer at 200 px and more. There the rendered tests show 1 to 7% refused and the real photos 17 to 32%, three to twenty times as many.
2. **It is not the label.** Rendered back views labelled "can't tell" (no lettering to read, 194 crops) are answered "can't tell" in 77 to 84% and refused in 5 to 13%: a plain rendered back is left open, as the follow needs. A plain real back is refused.
3. **Version 3.7 does not close it.** Its single run refuses as many real back views from 200 px as today's (32 and 21% against 21 and 28%). The five runs averaged refuse the fewest (17 and 19%), as in [[projects/drone/findings/finding-267-every-single-run-refuses-a-quarter|finding 267]].
4. **It is not one place.** Refused by place, today's / 3.7's run / averaged: park (59) 15 / 36 / 22%, playground (36) 17 / 28 / 17%, parking lot at dusk (19) 32 / 32 / 21%, mall (40) 52 / 22 / 18%.
5. **The simulator does not show it either:** in Gazebo the followed wearer is answered "not target" in 0.2 to 3.9% of the pictures ([[projects/drone/rounds/R044-the-averaged-main-classifier-with-the-new|R044]]).

**By eye** (a judgement on 38 real back views of 200 px and more that four of five runs miss, 76 that they find, and 40 rendered ones labelled target; no label pass):

- real, found: one sleeve is seen broadside with its lettering, the arm swung out or the back turned a quarter;
- real, missed: the arms hang by the body and the lettering is a thin edge or out of view; long dark hair lies over the top of the back and the shoulders; several are in deep or dappled shade or at dusk;
- rendered: the arms are held away from the body with the lettering broadside, large and white; the hair is short; the view is from above.

So the rendered wearer hardly ever shows what the real back mostly is. Which of these makes the model refuse is not tested.

## What this means for the next version

- **Row 1's mark measures something else.** The fixed tests' back views are small ones (64 of 84 under 200 px, [[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]); more stills can raise them without touching the refusals at the follow's sizes.
- **No rendered test and no simulated flight judges this gap today.** Only real pictures show it, and they may stop a version, not pass it.
- **The real photos do not overstate it for the drone** (written as a doubt at 11:58, answered 13:55): on the drone camera's own pictures, with right boxes, the models refuse 13 to 26% of the daylight backs. In flight it was 52%, because the chip's boxes sit too high ([[projects/drone/findings/finding-281-with-the-boxes-the-drone-uses|finding 281]]).
- **A first step that needs no render:** cover parts of the refused real crops (the hair, the arms, the trousers, the ground) and see where the "not target" goes away. It names what the stills lack before anything is rendered.

## What this does not show

- The drone's own camera from 2 m up: the real crops are a phone's at eye level, on two days, of one wearer with long hair. The camera's own recordings are labelled since ([[projects/drone/findings/finding-281-with-the-boxes-the-drone-uses|finding 281]]).
- The camera's angle, which is confounded: of the 322 rendered back views from 200 px only 13 are seen level (under 10 degrees down), 249 from 10 to 25 degrees and 60 from steeper; every real crop is a phone's at eye level. The 13 are refused in 15, 15 and 0% (2 crops at most), the others in 0 to 6%. So the rendered tests hold almost no back view as the phone saw it. Counted 11:58. **Corrected 13:55:** this line first said the drone looks about 25 degrees down on the wearer. At the follow's goal it would be about 22; as flown on 2026-12-20 (1.7 to 2.0 m up, 3.7 to 4.6 m away) it is 9 to 13, between the phone's level view and most of the rendered ones.
- Pose and light on rendered crops: 306 of the 322 walk. Low sun is refused most by the single runs (11 and 13% of 63 against 1 to 2% overcast), 5% by the averaged model.
- The pair: the torso classifier answers only where the main one says "can't tell", so it cannot undo a refusal.

## Record

`python -I tools/audit/back_refusals.py`: `tools/audit/results/2026-12-20/back_refusals.txt`. The sheets looked at are not kept (faces).

## Leads to

[[projects/drone/plan/data-version-next|The next version]]: a row of its own for the refused real back, and row 1's mark.
