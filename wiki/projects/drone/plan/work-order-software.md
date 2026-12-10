---
title: >-
  The software work order: what an agent can close
category: projects
tags: [drone, plan]
node: plan
id: work-order-software
status: current
replaces: "the software lines of the single work order of 2026-12-09"
sources:
  - "conversation:2026-12-09"
created: 2026-12-10T04:41:44Z
updated: 2026-12-10T04:41:44Z
summary: >-
  The ordered list of open software work. The Ready section is what an agent can start now; the two waiting sections are software that needs the owner's yes or a piece of hardware first.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# The software work order

**Status:** current. Parent: [[projects/drone/plan/work-order|the work order]] (the rules). The other list: [[projects/drone/plan/work-order-hardware|the hardware work order]]. How a line is worked: [[projects/drone/plan/iteration-loop|the iteration loop]]. The same list from the tool: `python -I tools/wiki_nodes.py list --ready`.

## Ready

An agent can start any of these now, in this order. None needs the drone, the camera, a purchase or the owner's yes.

1. **The close follow at 2.5 m behind, 2 m up** ([[projects/drone/plan/follow-goal|the follow goal]]): hold the distance ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]), protect the gap ([[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]), turn fast enough ([[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]]), the crossing ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]), height from the picture ([[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]), engaging only on a near person ([[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]]).
2. **The track through a crossing**, Gazebo: the lock passes to the new track when a crossing breaks the target's track ([[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]]); the tracker's swap ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]); the 3 s stop ([[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]]). Then the hover-and-turn set of [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] again and the look-alike set, and the default lock rule is decided ([[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]]).
3. **The rest of the baseline with the profile camera and the matched crop** (left over from [[projects/drone/rounds/R002-one-flight-profile-for-the-camera-the|R002]]; the hover-and-turn classifier set is flown, [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] and [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]]): the look-alike, Pi-speed and follow sets; it re-measures [[projects/drone/problems/C11-far-front-views-in-the-follow-called|C11]] and [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]]. The lock's other cases: [[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]], the start with the back turned [[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]], a person crossing in the crop [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]]. The crop itself: one shared cutting function and 192 px ([[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]]).
4. **The simulator's figure and worlds**, so the Gazebo sets can judge the classifier: [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]], [[projects/drone/problems/S3-the-classifier-sets-fly-in-plain-shape|S3]], [[projects/drone/problems/S4-the-figures-turn-on-the-spot|S4]].
5. **The camera's tilt in the yaw loop:** [[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]].
6. **The shade of blue**, a training setting that needs no render: [[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]] ([[projects/drone/problems/D4-the-classifier-may-be-reading-the-exact|D4]]).
7. **Later simulator work:** GPS and height errors [[projects/drone/problems/S8-gps-and-height-errors-are-not-in|S8]]; wind, a running target, uneven ground [[projects/drone/problems/S12-wind-a-running-target-and-uneven-ground|S12]]; the remaining scene copies [[projects/drone/problems/S10-three-scenes-have-no-gazebo-copy-and|S10]].
8. **Records:** the audit times [[projects/drone/problems/P2-audit-findings-75-to-78-carry-times|P2]]; version 3.4's folder [[projects/drone/problems/D7-version-3-4s-folder-holds-stills-of-a|D7]].

## Waiting for the owner's yes

Software, but not to be started: each needs a decision that is the owner's.

- **Data version 3.5** (the yes on its table: [[projects/drone/plan/data-version-3-5|the proposal]]): [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]], with [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]], [[projects/drone/problems/D3-wrong-accepts-are-over-the-2-percent|D3]] and the candidates [[projects/drone/problems/C1-head-kept-level-under-motion-capture-poses|C1]], [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]], [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]], [[projects/drone/problems/C5-camera-places-weighted-toward-the-flown-follow|C5]], [[projects/drone/problems/C6-a-second-video-test-set-with-the|C6]], [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]], [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]], [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]]; proposed additions from the review of 2026-12-10: [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]], [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]], [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]], [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]], [[projects/drone/problems/C20-the-test-crops-hold-no-target-with|C20]], [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]].
- **A torso crop for the classifier, cut from stills already rendered** (the yes on a new pool; no render): [[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]].
- **Following from the side** (the owner's go): [[projects/drone/problems/L6-from-straight-behind-the-classifier-cannot-confirm|L6]], [[projects/drone/problems/C8-viewpoints-from-a-confirm-manoeuvre-to-the|C8]].
- **A commit of the working tree** (when the owner asks): [[projects/drone/problems/P4-the-working-tree-holds-days-of-uncommitted|P4]].

## Waiting for hardware

Software an agent will do, but only after the named hardware item is done. Until then these are not in any plan.

- After the camera is on the bench ([[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]]): its noise [[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]] and [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]], its detector's speed [[projects/drone/problems/S6-the-cameras-own-detector-speed-is-not|S6]] and [[projects/drone/problems/D6-the-detector-misses-far-and-half-hidden|D6]].
- After the drone is weighed and hovered ([[projects/drone/problems/H2-esc-rating-weights-and-hover-time-are|H2]]): the QAV250 model refit [[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]].
