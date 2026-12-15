---
title: >-
  Finding 97: Used only where the whole crop can't tell, the torso crop confirms the wearer from behind in the close follow (48% of back-view time against 7%) without draining the lock
category: projects
tags: [drone, finding, audit]
node: finding
id: 97
number: 97
status: recorded
when: 2026-12-10 05:18-05:56
sources:
  - "local: tools/audit/results/2026-12-10/chain_r012b/"
created: 2026-12-10T10:57:13Z
updated: 2026-12-10T10:57:13Z
summary: >-
  Torso crop only when the whole crop can't tell: in the 2.5 m follow the wearer's back reads target 48% of the time (7% without), all 3 runs lasted; hover 4 of 5, look-alike 5 of 5. One 1.1 s wrong follow came from a tracker swap with a full-size crosser.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 97: Used only where the whole crop can't tell, the torso crop confirms the wearer from behind in the close follow (48% of back-view time against 7%) without draining the lock

*Measured in [[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|round R014]], 2026-12-10 05:18-05:56.*

## What was found

Default lock rule, the shirt classifier with the torso classifier added (`classifier_torso_mode=when_unsure`, people at least 200 px tall).

| Set | Runs passed | Back views: target / not / can't tell | Back views held | Wrong follows over 1 s |
|---|---|---|---|---|
| hover | 4 of 5 (one stopped at 0 s at start-up) | 5% / 0% / 95% | 16 of 16 | none |
| look-alike world | 5 of 5 (4 of 5 without the torso, R011) | 5% / 0% / 95% | 20 of 20 | none |
| 2.5 m follow | 3 of 3 lasting 100 s, in band 76-78% | **48%** / 0% / 52% (7% / 0% / 92% without, R011) | - | 1 (1.1 s) |

- At the hover distance most boxes are under 200 px, so the torso crop rarely speaks; in the close follow (people about 570 px tall) it confirms the wearer's back half the time and never says "not target".
- The one wrong follow is a tracker swap, not the torso: the red crosser, nearer and about the wearer's size, walked over them and took their track; crossing doubt dropped it after 1.1 s and the lock came back to the wearer 1.7 s later.

## Record

- Saved output: `tools/audit/results/2026-12-10/chain_r012b/` (the queue's name for this round).
- Limits: 3 follow runs; one classifier seed for each crop.

## Leads to

[[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]] (done: adopted with the classifier), [[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]] (a lock from behind is now possible at close range), [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] (a full-size crosser can still take the track for about a second).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
