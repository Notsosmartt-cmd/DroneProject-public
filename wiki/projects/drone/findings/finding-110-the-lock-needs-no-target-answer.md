---
title: >-
  Finding 110: The lock needs no target answer from behind
category: projects
tags: [drone, finding, audit]
node: finding
id: 110
number: 110
status: recorded
sources:
  - "conversation"
created: 2026-12-11T00:03:25Z
updated: 2026-12-11T00:03:25Z
summary: >-
  The lock needs no target answer from behind
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 110: The lock needs no "target" answer from behind

*Written 2026-12-10 19:10 from rounds R014, R020, R021 and finding 106.*

## What was found

From behind at the follow distance the shirt's print is out of sight, and every classifier answers "can't tell" for most back views: 96% in hover with the version 3.5 pilot classifier and 95% with the adopted one; in the 2.5 m follow about half of the frames, the torso classifier supplying much of the "target" answers ([[projects/drone/findings/finding-094-in-gazebo-the-torso-crops-more|finding 94]]). Yet every follow with the adopted lock rule lasted to the end (R020: 3 of 3 at the Pi's speed; R021: 3 of 3 at both speeds; R014). The per-second rule keeps the lock while the answers are "can't tell" and drops it only on a run of "not target" ([[projects/drone/findings/finding-093-with-the-per-second-lock-rule|finding 93]]). So the classifier's job from behind is not to confirm the wearer but **not to call the wearer "not target"**; its job at a crossing is to tell the wearer from the other person, where a side or front view usually shows.

The version 3.5 pilot shows the cost of chasing "target" from behind: the back-view rule (80 px of readable print, problem [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]]) labelled the near back views "can't tell", which is right, but the pilot then held 40% fewer target crops and lost accuracy everywhere ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]]).

## Record

- R020 `tools/audit/results/2026-12-10/chain_r020b/`, R021b `chain_r021b/`: the classes while seen, by view.
- The version 3.5 pilot's training labels: 110 target / 578 not target / 470 can't tell.

## Leads to

The next data version (problem [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]) aims at "not target" from behind staying rare and at telling the wearer from look-alikes ([[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]], [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]]), not at more "target" answers from behind. Near back views stay "can't tell" but come with enough target crops from the sides and front at the same distances to keep the classes balanced.
