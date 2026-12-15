---
title: >-
  Finding 114: Close range has been the weak point since version 3.2
category: projects
tags: [drone, finding, audit]
node: finding
id: 114
number: 114
status: recorded
sources:
  - "conversation"
created: 2026-12-11T01:24:39Z
updated: 2026-12-11T01:24:39Z
summary: >-
  Close range has been the weak point since version 3.2
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 114: Close range has been the weak point since version 3.2

*Traced 2026-12-10 20:00 for the owner, who remembered an earlier note that the models fail close to the target.*

## What was found

The note is right, in four places:

1. **Finding 71 (2026-12-09 16:15):** on version 3.2's test, back views are read as target 18-22% of the time at every distance; going closer only turns "not target" into "can't tell". No test crop is nearer than 4 m.
2. **Round R010 (2026-12-10):** at the end of each leg of the follow course the drone closed to 1.1 m; the picture held only the person's head and shoulders at its bottom edge; the colour check read that box as "not target" and dropped the lock. The node's crop cut as in training (R008), the per-second lock rule (R011) and the tracker's cover guard (R010) ended those drops.
3. **[[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]], "the classifier throws away the close view":** the whole-person crop spends most of its 128 px on legs and background; the torso classifier was built for this (adopted R014).
4. **The camera-distance plan page:** the follow spends 74% of its time 2-4 m from the person; version 3.2's batch `a` has 2 of 877 wearer crops there. Version 3.2 was made for the old 9 m follow: cameras 4-28 m from the group in four bands (4-8, 8-12, 12-18, 18-28 m), 2-13 m up.

Where it stands: close range no longer breaks the lock, because the classifier answers "can't tell" from behind rather than "not target" ([[projects/drone/findings/finding-110-the-lock-needs-no-target-answer|finding 110]]). The classifier is still untrained at the follow's distance. Version 3.5 tried to fill that range and its back-view rule left it with 40% fewer target crops ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]]). The follow's band failure today is in the control, not the vision ([[projects/drone/findings/finding-111-the-follows-band-does-not-depend|finding 111]]).

## Record

- Sources: findings 71, 106, 110, 111; rounds R008, R010, R011, R014; `wiki/projects/drone/plan/data-camera-distance.md`; `sim/shirt_render/viewpoints.py` (`DISTANCE_M`).

## Leads to

[[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]] (what the next version does at 2-4 m), [[projects/drone/problems/D9-version-3-5s-changes-were-never-tested-one|D9]] (each of version 3.5's changes on its own).
