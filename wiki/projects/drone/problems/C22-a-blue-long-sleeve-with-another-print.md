---
title: >-
  C22: A blue long-sleeve with another print is the look-alike accepted most often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C22
area: data-candidate
status: waiting
lane: a data version
track: software
blocked_by: "L13"
taken_into: "3.5, 3.6"
verdict_for: "3.5, 3.6"
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:58:57Z
updated: 2026-12-20T16:43:46Z
summary: >-
  The look-alike in a blue long-sleeve with another print is called target on 6.8% of its test crops, the highest of any role; training has one other print image.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C22: A blue long-sleeve with another print is the look-alike accepted most often

**Status:** waiting for L13's Gazebo test; (versions 3.5 and 3.6; kept for its Gazebo test, L13, verdict 2026-12-17) · **Who:** software (an agent can close it) · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More not-target people in a blue long-sleeve top with some other print, with several other prints (letters, a logo, stripes on the sleeve) at the sizes and views where the target's own print is only just readable.

## Evidence

Version 3.2's 128 px classifier, five seeds, the test crops of version 3.2 and the version 3.3 pilot (`tools/audit/slice_scores.py`): 6.8% of 77 crops of the look-alike with another print (`print_long`) are called target, the highest of any role (the same cloth without the print 4.7%, navy long-sleeve 2.2%, other blue long-sleeve 2.0%, other colours 0.4%, blue short-sleeve 0%). The version 3.3 pilot's own classifier (192 px, five seeds, trained on the pilot alone with 54 crops of this look-alike) accepts it on 28.8%. It is the same cloth with one other white print (`make_other_print.py`), so it differs from the target only in what the print says.

## Tested so far

The existing v3.5 checkpoints' validation cap still accepts 46.5% of definite broad-test alternate-print negatives and 10.0% in the pilot test. The 2–4 m pilot slice has only five definite alternate-print test crops. The proposed v3.6 render remains pending. [[projects/drone/findings/finding-180-the-validation-cap-leaves-the-broad|180]].
- 2026-12-17 ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]): with version 3.6 added, people in another print are let in less on the real photos at equal strictness (blue tops 1.6% against 5.8%). The look-alike test in Gazebo ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]) with version 3.6's models is still to fly.

## Plan

Row 3 of version 3.6. **Needs:** row 2's rule. **Built with:** row 4 (C3), which uses the same options.

**Change:** `sim/shirt_render/env_render.py` (new options), `sim/shirt_render/batch_sizes.py` (a size `near`).
**Leave alone:** the role weights of versions 3.2 to 3.5; the old test sets.

**Why the pilot alone cannot do it:** version 3.5's validation batch had 193 stills with somebody under 4 m, and 45 sightings of another print among them; 19 of those gave a firm label. Its pilot's test split had 5.

**Steps**

1. `--lead-roles target:1,print_long:1,blue_long_exact:1`: in stills from the near band, who the lead person is comes from these weights. The lead is the one placed at the drawn distance and facing (`group[0]`). Draw from a random stream of its own, so every other still of a seed stays the same.
2. `--near-share S`: the share of stills whose camera place is under 4 m.
3. In the near band, aim a third of the look-alikes' facings at 60 to 120 degrees, where the sleeve print is only just readable.
4. A size `near` in `batch_sizes.py`: test-only places, about 25 stills each, for a batch `neartest1`. The pilot keeps its usual mix, with the lead weights on.
5. From the calibration batch, count firm other-print crops for each near still, and set the stills needed for 60. *Check:* at least 60 firm other-print crops at 2-4 m in validation and in test, from at least 8 scenes in validation and all 6 test places; all four prints present.

**If it fails:** fewer than 60: add a second batch with another name; never count the same still twice. If most are "can't tell", move the facings forward before adding stills.

Order and commands: [[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]].

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-11: measured in flight. In Gazebo the print look-alike (`mpfb_print`, rounds R027b-R030) took a wrong lock for over 1 s in 10 of 30 hover runs (up to 15 s), the classifiers answering "target" on it at close range; no lock option removed it (problem L13). This is now the largest wrong-follow risk measured.
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15: version 3.6 approved by the owner, with this in it.
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Kept, for its Gazebo test first.** The other prints help offline: taken out of version 3.5 they were accepted 87% against 70% (finding 118), and with version 3.6 people in another print are let in less on the real photos at equal strictness ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]). What decides is the lock: the print look-alike crossings in Gazebo with version 3.6's models (L13) before any more are rendered.
- 2026-12-17, 12:55: status waiting for L13's Gazebo test: everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): kept: let in on 12.5% of 472 rendered test crops, as by versions 3.2 (13.3%) and 3.6 (12.0%); it is 59 of the 106 strangers let in. From the front 15%, the side 25%, behind 4%. One weakness with strangers in white prints on dark tops ([[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]]): a light print reads as the shirt.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]] · goes with [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]]
- 2026-12-19: the owner: the look-alike is to be solved by the data, not as a priority; it does not hold the drone back from flying.
