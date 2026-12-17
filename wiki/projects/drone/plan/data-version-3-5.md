---
title: >-
  Data version 3.5: proposed, not agreed
category: projects
tags: [drone, plan]
node: plan
id: data-version-3-5
status: current
scored: 2026-12-10
sources:
  - "local: sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/MANIFEST.md"
created: 2026-12-10T04:07:31Z
updated: 2026-12-10T08:01:13Z
summary: >-
  Data version 3.5 is a proposal: eight changes bundled, each with what it should improve and how it is judged, in the version's MANIFEST. Nothing renders until the owner says yes to that table.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Data version 3.5: agreed, being built

**Status:** agreed by the owner 2026-12-10, every row except row 6 (C10); being built ([[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]). Nothing is rendered and the pool is not in `data_pools.json`. Back to the [[projects/drone/drone-project-overview|project hub]].

The proposal itself, with the "Proposed improvements" table the data rules ask for, is `sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/MANIFEST.md` (the rules: `docs/DATA_POOLS.md`).

## What it bundles

- Near views for the close follow: [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]]
- Camera places weighted by what was flown: [[projects/drone/problems/C5-camera-places-weighted-toward-the-flown-follow|C5]]
- The back-view label rule: [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]]
- The level head: [[projects/drone/problems/C1-head-kept-level-under-motion-capture-poses|C1]]
- A validation batch of its own: [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]]
- A second person in front of the target in the crop: [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]]
- More of the same cloth without the print: [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]]
- A second video test set: [[projects/drone/problems/C6-a-second-video-test-set-with-the|C6]]

## Proposed additions (review of 2026-12-10, finding 85)

- Direct sun: [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]]
- Among trees: [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]]
- Snow: [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]]
- People cut by the frame or half hidden: [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]]
- Targets in a crouch, sit, kneel or bend, and enough of them in the test: [[projects/drone/problems/C20-the-test-crops-hold-no-target-with|C20]]
- The same cloth with other prints: [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]

Separate, and needing no render: a torso crop for the classifier, [[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]].

## For the decision (2026-12-10)

- A yes starts a smoke test, a calibration batch (about 150 stills, about 20 minutes) and a pilot of about 600 stills with a validation batch of about 540 (about 2.5 hours of rendering, an estimate), then five training seeds scored against versions 3.2 and 3.3. A full batch only if the pilot wins clearly.
- Since rounds R008 and R009 two rows matter less for the lock: the back-view label rule ([[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]]; the "not target" answers in flight came from the node's crop) and the second person in the crop ([[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]]; under the per-second rule no crossing dropped the lock, and it needs a label rule of its own). [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]] is the row to leave out if the bundle is to be smaller; snow ([[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]]) matters only for flights in snow.
- The torso crop ([[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]]) is a separate yes: no render, a new pool cut from stills on disk.

## What it does not fix

The lock rule ([[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]], [[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]], [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]]), the Gazebo figure ([[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]]), the shade of blue ([[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]], a training setting), camera noise ([[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]]), the detector beyond 15 m ([[projects/drone/problems/D6-the-detector-misses-far-and-half-hidden|D6]]).
- Judged also by the distance report ([[projects/drone/plan/data-camera-distance|camera distance in the training data]]).
