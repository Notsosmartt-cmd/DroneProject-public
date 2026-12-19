---
title: >-
  C26: No close views of the wearer from behind, the follow's own view
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C26
area: data-candidate
taken_into: "3.7"
verdict_for: "3.7"
status: done
track: software
blocked_by: ""
sources:
  - "conversation"
created: 2026-12-17T06:18:20Z
updated: 2026-12-19T13:43:48Z
summary: >-
  No close views of the wearer from behind, the follow's own view
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# C26: No close views of the wearer from behind, the follow's own view

**Status:** in data version 3.7 (2026-12-18): mark missed: +1.8 (−2 to 5) on its own test part, +7 wanted, no gain on the real photos; the stills stay in the base, no more are planned ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).

## Candidate

In the next version: a job of its own, close and from behind (1.5 to 3.5 m, the camera 1.5 to 2.6 m up, looking down 15 to 35 degrees), labelled by the sleeve lettering and what else shows, as the back rule has it. Waits for a version the owner agrees to.

## Evidence

Following 2.5 m behind at 2 m up, the drone sees the wearer from behind, about 535 px tall. Version 3.6's training holds 1 such crop in 1,425 of the wearer (over 400 px, from behind), with no firm label; version 3.2 holds 5 in 803 ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]). The close job faces the wearer; the back job is at 111 px. No still carries two jobs.

## Tested so far

Nothing trained or rendered for it. The test, when a version takes it up: its own part of the module test (150 firm targets), +7 points against the same number of plain stills; and the follow in Gazebo with the Pi's models: no drop of the lock while the wearer walks straight on.
- 2026-12-17, before the training stills (triage of the candidates): nothing like this view exists in any still, so it cannot be tried on what there is. The first look is a calibration batch of 150 test-only stills (`sim/shirt_render/batch_sizes.py` calib) once version 3.7 is agreed: how many firm targets the 30 px back rule gives at 1.5 to 3.5 m from behind, and how today's averaged model scores them, before any training stills are rendered.

## History

- 2026-12-17: entered from [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]].
- 2026-12-17: row 2 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 2.
- 2026-12-19, verdict for version 3.7: **done:** the mark on its own test part missed (+1.8, −2 to 5; +7 wanted) and no gain on the real photos, so no more stills of it; those there are went into the new torso classifier with the rest, which confirms the wearer from behind at 2.5 m in 99% of the pictures in flight (finding 251). Which stills gave that was not tested apart ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).
