---
title: >-
  C19: People cut by the frame or half hidden are rare in the stills
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C19
area: data-candidate
status: waiting
lane: a data version
track: software
blocked_by: "D1"
taken_into: "3.5, 3.6, 3.7"
verdict_for: "3.5, 3.6, 3.7"
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-20T16:43:46Z
summary: >-
  Only 11 of 302 test targets are under half visible and none is cut by the frame, while the close follow cuts the feet on 6-26% of frames and the head on 4-16%.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C19: People cut by the frame or half hidden are rare in the stills

**Status:** in data version 3.7 (2026-12-18): nothing new rendered for it; no loss on 3.6.2's cover test ([[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]]); (versions 3.5 and 3.6, 3.6.2's cover job; mark not met, waits for 3.7 row 8's tests, verdict 2026-12-17) · **Who:** software (an agent can close it) · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

Stills where the frame cuts the person at the feet, the head or one side, and where a trunk or another object hides part of them, with a label rule for what still shows. The close follow and the forest both produce these.

## Evidence

The same scores by the share of the person visible: under 0.5 visible 60% target on 11 crops; 0.7-0.85 on 17 crops; 0.95 and more on 231. In the follow at 2.5 m behind (rounds R004 to R007) the frame cut the feet on 6-26% of frames and the head on 4-16% (`ladder_report.txt`). The renders aim the camera at the group, so a person at the frame's edge is an accident there. Goes with [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]] (near views).

## Tested so far

Not yet.
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): on the real photos neither being cut by the picture's edge (70% found against 67%, 33 crops) nor hidden in part by an object (64% against 68%, 67 crops) goes with a miss. Version 3.6's cover stills: 59.0% on the real photos, under plain stills of the same number ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]). No more of them in [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]] until a larger test can judge them.

## Plan

Row 9 of version 3.6: the props in front. (The cut by the frame is version 3.5's and stays.) **Needs:** row 2's rule.

**Change:** `sim/shirt_render/occluders.py` (new), `sim/shirt_render/env_render.py` (`--cover 0.15`), `sim/shirt_render/raycast_bvh.py` (props in the people's ray test).
**Leave alone:** `id_pass()` in `sim/shirt_render/env_common.py`: it already cuts out everything that is not a person, so a prop in front hides the person there without a change.

**Steps**

1. **Four props from plain shapes:** a post (5 to 15 cm thick), a rail (one to three bars, 2 to 6 cm), a slide's edge (a curved board), a trunk (15 to 40 cm, rough). Colours and roughness drawn; made once, then moved and hidden as people are.
2. **Place one** between the camera and the lead person, 0.3 to 1.5 m in front of them, standing on the ground there. Draw which part it covers: legs, torso, one side. Own random stream.
3. **Measure the cover:** a second pass of `id_pass()` without the prop; hidden share = 1 - pixels with / pixels without. Keep 10 to 60%. Write `cover` and `cover_prop` into the still's record and the index.
4. **The ray test:** add the prop to `PeopleCaster`, or `visible_raycast` will say the person is in full view.
5. **Paired stills** for each prop: clear, partly covered, fully covered. *Check:* full cover leaves no print pixel and no "target" label; colour picture and mask agree along the prop's edge.
6. Put props on other people too, at the same rate. Otherwise the prop itself becomes a sign of the wearer.
7. *Check on the pilot:* people found on the tagged test stills within 10 points of the clear ones; then train with and without them.

**If it fails:** the stock detector misses most people covered by over 40%: cap the cover there and note it. The shirt classifier never sees a person the detector missed.

Order and commands: [[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]].

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-15: on the labelled real footage the wearer's torso is partly behind an object in 83 of 794 sightings (10%; 15% at the playground), and the detector missed the wearer altogether in 23 frames, 12 of them at the playground ([[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]).
- 2026-12-15, later: the owner: "Add both rows". Props in front of the person (post, rail, slide edge, trunk) are row 9 of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]]; the cut by the frame stays in its row 1. The shirt model finds real targets as often behind an object (33 of 64) as clear (259 of 488), so the gain looked for is the detector's ([[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]).
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15: version 3.6 approved by the owner, with this in it.
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Mark not met.** People cut by the frame (3.5 row 12, no difference) and solid things in front (3.6 row 9; 3.6.2's cover job +3.7 on its own part, −4 to 11, real photos −1.8). On the real photos being cut or half hidden goes with no more misses ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]). The cover stills stay in the base; [[projects/drone/plan/data-version-3-7|3.7]] adds none until a test of 150 targets can judge them (row 8).
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 8 (larger tests; its own cover stills are not rendered again).
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): kept for the real crops only: on rendered crops the wearer under half visible is found in 97% of 39; real crops hidden by an object stay at 67 against 80%.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- 2026-12-19, verdict for version 3.7: **kept:** nothing new rendered for it; no loss on 3.6.2's cover test ([[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]]). Next: [[projects/drone/plan/data-version-next|the next version, proposed]].
- 2026-12-21: real evidence: when the drone climbs over a wearer walking back towards it, the wearer is cut by the bottom edge and the shirt check turns the head-and-shoulders view down (flight 45, about 91 s Pi time; [[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]).
