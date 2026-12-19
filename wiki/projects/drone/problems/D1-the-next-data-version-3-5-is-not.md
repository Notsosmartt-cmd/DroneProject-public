---
title: >-
  D1: The next data version (3.5) is not agreed
category: projects
tags: [drone, problem, data]
node: problem
id: D1
area: data
status: waiting
lane: a data version
track: software
blocked_by: "the owner's yes"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-19T13:43:49Z
summary: >-
  The next data version is not agreed. Waiting for it: the level head (candidate 1), the back-view label rule (2), a validation batch (3), camera places weighted by what was flown (5), a second video test set (6), crossings in the crop (10), near views for the goal (13), the same c
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D1: The next data version (3.5) is not agreed

**Status:** data version 3.7 approved by the owner 2026-12-18, rendered, trained and scored once; whether it becomes the base is the owner's, after its comparison sets; (version 3.5 lost its pilot; version 3.6 approved 2026-12-15) · **Area:** data · **Tested first in:** a data version · **Who:** software (an agent can close it)

## Problem and evidence

The next data version is not agreed. Waiting for it: the level head (candidate 1), the back-view label rule (2), a validation batch (3), camera places weighted by what was flown (5), a second video test set (6), crossings in the crop (10), near views for the goal (13), the same cloth without print (15)

## Fix

One bundle, version 3.5, proposed to the owner with its "Proposed improvements" table; pilot before full

## Test and pass mark

The loop's stations 2 to 6 against version 3.2's figures

## History

- Entered 2026-12-09 from the roadmap's register (state then: proposal written 2026-12-09 at the owner's request (`sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/MANIFEST.md`); nothing rendered; waits on the owner's yes on its table).
- 2026-12-10: agreed: the owner's yes, 2026-12-10: version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21). Generator work, smoke, calibration and pilot follow under the iteration loop.
- 2026-12-10 13:22: version 3.5's pilot trained, scored and flown: worse offline, the same in Gazebo ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]], [[projects/drone/findings/finding-110-the-lock-needs-no-target-answer|finding 110]]); no full batch. Waiting for the owner's choice of what the next version (3.6) changes.
- 2026-12-11: what a next version would carry, from findings 117 and 118: the near band, the flown places and the other prints kept; row 3's back-view rule dropped or changed; a larger validation batch (C3). Waiting for the owner.
- 2026-12-11: the proposal for the next version is written: [[projects/drone/plan/data-version-3-6|data version 3.6]] (proposed; waits for the owner's yes).
- 2026-12-15: [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]] reworked at the owner's request with what has been learned since 2026-12-11: the back-view rule's replacement chosen ([[projects/drone/findings/finding-171-changing-the-back-view-rule-affects|finding 171]]), the look-alike and validation rows given counts ([[projects/drone/findings/finding-173-a-validation-only-2-percent-cap|finding 173]], [[projects/drone/findings/finding-180-the-validation-cap-leaves-the-broad|finding 180]]), and two new rows, the mounted camera's tall shape ([[projects/drone/problems/C24-the-stills-are-landscape-the-mounted-cameras|C24]]) and the cloth's brightness and shading ([[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]]). Still waits for the owner's yes; nothing rendered.
- 2026-12-15, later: rows 8 (a second person, [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]]) and 9 (objects in front, [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]]) added to [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]] at the owner's word. Still waits for the yes to render.
- 2026-12-15, later: the nine rows of version 3.6 have build plans ([[projects/drone/plan/data-version-3-6-build|the order of work]]). Still waits for the yes to render.
- 2026-12-15: the owner: "set data version 3.6 as approved". All nine rows. Nothing built or rendered yet; the next step is step 1 of [[projects/drone/plan/data-version-3-6-build|the order of work]].
- 2026-12-17: what goes with a real miss measured ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]); the training tests saved as a plan, not run ([[projects/drone/plan/training-tests|the training tests]]).
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); rows 1, 2 and 4 to 8. Built next: paired stills, smoke, calibration, the count, the first batch of 2,500.
- 2026-12-18, 03:25: the owner: "Yes, let it block": a clear loss on the real photos stops version 3.7. In `compare_rules.json` and `tools/audit/compare_versions.py` before any training.
- 2026-12-18, 16:07: version 3.7 scored: marks 2 and 4 met, 1, 3 and 5 missed ([[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]]); why, 17:50: [[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]].

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- 2026-12-16: version 3.6's pilot rendered, trained and compared: failed its pass mark ([[projects/drone/findings/finding-212-version-3-6s-pilot-fails-its-pass|finding 212]]). No full batch of it. What comes next is the owner's.
- 2026-12-16: version 3.6 rendered again, one job a still (version 3.6.2: 1,748 training stills, 750 for the module test), trained and scored ([[projects/drone/findings/finding-220-version-3-6-passes-its-marks-on|finding 220]]): it passes its marks on the renders (+16.0 on the hard cases, +5.1 on the fixed tests) and is the base for the next version; on the real photos it is worse (-6.9), and through the whole chain on the real clips today's model stays best, so it is not on the drone. Left of version 3.6: the look-alike test in Gazebo ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]) and the averaged models through the chain.
- 2026-12-17: why version 3.6 loses on the real photos, fault by fault: [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]. Three candidates for the next version from it (C26, C27, C28).
- 2026-12-17: more stills do not raise the real score and version 3.6's plain stills lower it ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]); what to try before any render: [[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]].
- 2026-12-17: the owner asked for every proposal to be written as version 3.7's plan: [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]]. Proposed, not approved; nothing built.
- 2026-12-17: the approach looked at again at the owner's request ([[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]): mostly variation was added since version 3.2 and the training never changed; version 3.7's Part A now puts the training recipe first (rows A6 to A9).
- 2026-12-19: version 3.7 closed: its comparison sets ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]), its torso classifier in the simulator ([[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]). What a next version would carry: [[projects/drone/plan/data-version-next|the next version, proposed]]. Waits for the owner: version 3.7 as the base, and when to start.
- 2026-12-19: the owner: "Use 3.7 as the base". The base of the next version is version 3.7 whole (versions 3.2, 3.6.2 and 3.7's first batch). Left for the owner: when to start, and which of the proposed changes.
