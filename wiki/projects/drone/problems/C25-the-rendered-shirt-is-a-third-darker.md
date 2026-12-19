---
title: >-
  C25: The rendered shirt is a third darker and flatter than in the real crops
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C25
area: data-candidate
status: done
track: software
found_in: the flight and footage review of 2026-12-15
blocked_by: ""
taken_into: "3.6, 3.7"
verdict_for: "3.6, 3.7"
sources:
  - "data/real-footage-review-2026-12-15/cloth_look.csv"
created: 2026-12-15T17:06:10Z
updated: 2026-12-19T13:43:48Z
summary: >-
  The rendered shirt is a third darker and flatter than in the real crops
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# C25: The rendered shirt is a third darker and flatter than in the real crops

**Status:** in data version 3.7 (2026-12-18): the cloth is as bright as the real one now (42% against 44%); not tested apart ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).

## Candidate

A data candidate for the next version, never a version of its own. Before that, a paired check with no pool: the same still with the light and the cloth's base colour raised until the cloth reads 43%, and with baked folds or shading (rows 4 and 5 of [[projects/drone/plan/synthetic-quality-execution|the synthetic data improvement plan]]), measured with `data/real-footage-review-2026-12-15/cloth_look.py`. A training setting that needs no render (brightness and contrast drawn wider, as [[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]] does for the shade) can be tried first.

## Evidence

In the 68 real crops labelled target the cloth's brightness is 43% (middle half 32 to 49) and its light-to-dark range 27%; in the rendered training crops 27 to 28% and 17 to 19%. Hue and saturation agree ([[projects/drone/findings/finding-200-in-the-real-crops-the-shirts|finding 200]]). The cloth in the renders forms no folds of its own. The real crops are from a phone, not the drone's camera, which has darker shadows ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]).

## Tested so far

Nothing yet. How it would be judged: on the paired stills the cloth's brightness and light-to-dark range fall inside the real crops' middle half. With the training setting: five seeds, the usual tables, and the answers on the 202 reviewed real crops (reference only) not worse.

## Plan

Row 7 of version 3.6. **Needs:** nothing to start; the paired stills come before anything else here.

**Change:** `sim/shirt_render/env_render.py` (`--look`, `--expose-range`), `sim/shirt_render/people.py` (the cloth's folds), `data/real-footage-review-2026-12-15/cloth_look.py` (read any folder of crops).
**Leave alone:** the photo-derived print and lettering; the shirt's hue, which already matches within 4 degrees.

**Steps**

1. **Nine paired stills,** the wearer at 3 m, front, side and back, under sun, low sun and overcast; same seed, body and pose. Render each:
   - a. as now (AgX, no look, exposure aimed at 0.32 to 0.48);
   - b. with a higher-contrast AgX look (take the names from Blender's own list);
   - c. with the exposure aimed at 0.40 to 0.58;
   - d. b and c together;
   - e. d with deeper folds: the noise that pushes the cloth in and out in `people.py` is 5.5 mm; try 10 and 15 mm, strongest at the elbows and waist;
   - f. as a reference only, one garment with a short cloth simulation.
2. **Measure** each with `cloth_look.py`. *Check:* brightness 32 to 49%, light-to-dark 17 to 34%, hue still within 4 degrees; the whole cut-out's contrast 12 to 19%.
3. **Look** at the print: not stretched, not burnt out, the sleeve lettering as readable as in a.
4. Take the simplest of b to e that passes; draw it as a range, not a fixed value. Write look, exposure and fold depth into the still's record.
5. *Check on the calibration batch:* the middle half of the rendered crops overlaps the real crops' middle half on both measures. Report the labelled real crops; do not tune on them.

**The camera's own look** (softness, noise, its tone curve) is D13, put on in training. Keep the two apart: the contrast must not be added twice.

**If it fails:** brightness passes and light-to-dark does not: that is the folds, not the light; go to e, then f. If only f passes, stop and bring its render time to the owner.

Order and commands: [[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]].

## History

- Found 2026-12-15 while the work order was checked against the flight and footage review. Not weighed against the list yet.
- 2026-12-15, later: weighed at the owner's request: row 7 of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]], after its paired stills. Waits for the owner's yes to the version.
- 2026-12-15, later: the whole picture is flatter too, not only the cloth: a person's cut-out has 10 to 11% contrast in the renders against 16% in the real footage ([[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]]). The stills use Blender's AgX view with no look; a tone curve with the camera's contrast is a second way to the same end, beside the light.
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15: version 3.6 approved by the owner, with this in it.
- 2026-12-17 ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]], [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]): version 3.6 brought the cloth half way (brightness 29 to 38%, real 44 to 48%; shade 17 to 21%, real 28 to 31%); the hue is still 218 against 224 and the whole crop's contrast still 11% against 14 to 15%. The new look is not what loses on the real photos (58.9% with it, 53.4% without, version 3.6's pilot).
- 2026-12-17: row 7 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): on the real photos the cloth's brightness is the strongest sign of a miss (found 72 / 67 / 62% by thirds); the hue shows none. Row 7 of version 3.7 rewritten: brightness and shade, not hue.
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Kept, as [[projects/drone/plan/data-version-3-7|3.7]] row 7, after training test T7.** Version 3.6 brought the cloth half way to the real brightness ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]), and rendered crops are still told from real ones 93 to 98% of the time ([[projects/drone/findings/finding-228-rendered-crops-are-told-from-real|finding 228]]). The cloth's brightness is the strongest sign of a real miss ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]); T7 tries it as a tone step on the stills there are before anything is rendered.
- 2026-12-17, 11:18: training test T7 ([[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]): the cloth brought up to the real brightness on the training pictures lifts the brightest real cloth third from 62% to 67% with no loss on the fixed tests (+0.4 averaged); the whole real score stays (67%). Rendering the cloth as bright as the real one (3.7 row 7) is supported; the step itself goes into step 6 on base36.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 7.
- 2026-12-18, 03:15: version 3.7's paired stills: a gain on the cloth raises its brightness by 8 points (32 to 40% on 8 stills; the shade node alone stops at 2.0); deeper shaded folds do not widen the light-to-dark range (21 to 19%, real 28%).
- 2026-12-19, verdict for version 3.7: **done:** the rendered cloth is as bright as the real one (42% against 44%) and inside its middle half; what that alone is worth was not tested ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).
