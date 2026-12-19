---
title: "Proposed: what the next data version would carry"
category: projects
tags: [drone, plan, data]
node: plan
id: data-version-next
status: proposed
sources:
  - "conversation: the owner, 2026-12-17 to 2026-12-19"
created: 2026-12-19T13:50:00Z
updated: 2026-12-19T13:50:00Z
summary: "Version 3.7 whole is the base (the owner, 2026-12-19). Proposed, waits for the owner's yes: strangers in printed and patterned tops, more plain stills from every side, the main and the torso classifier trained and judged as a pair; nothing more of the follow, close and beside jobs"
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Proposed: what the next data version would carry

**Status:** the base is decided (the owner, 2026-12-19: "Use 3.7 as the base"); the changes are proposed, nothing is started. A version starts only on the owner's word.

**The base:** the training stills of version 3.7 whole, that is versions 3.2, 3.6.2 and 3.7's first batch (recipe `cls_q_all`, 12,549 crops; for the torso classifier `cls_torso2`). New stills are added to it, nothing of it is replaced. What a new version is compared with: `cls_q_all` (averaged 81.2% on the real photos, 93.2% on the fixed rendered tests). Built by [[projects/drone/plan/data-version-process|the process]]; what came before: [[projects/drone/plan/data-version-3-7|data version 3.7]].

## Proposed changes

| # | Change | Why | Judged by |
|---|---|---|---|
| 1 | **Strangers in printed and patterned tops, not only blue ones** ([[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]], [[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]) | version 3.7's own weakness: a dark sweater with a white graphic is called the shirt on 31 of 40 looks, version 3.2 9 of 40 ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]) | a test part of its own, 150 crops; seconds on strangers on the node's chain |
| 2 | **More plain stills, the wearer from every side** ([[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]]) | the one kind with a clear gain on the real photos, +6.2 (2 to 11); a quarter, half and all of 3.7 gave 70.1, 73.6 and 81.2% on averaged models, not levelled off ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]) | real photos no loss, fixed tests +3 |
| 3 | The look-alike in another print at close range ([[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]], [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]) | one run in three locks on it whatever the pair ([[projects/drone/findings/finding-251-in-the-simulated-follow-the-new|finding 251]]); the owner, 2026-12-19: for the data side, not a priority, no limiter for flying | 15 crossings in the simulator |
| 4 | **The main and the torso classifier trained from the same stills and judged as a pair** | an old torso classifier hid what a new main one could do, and the torso classifier alone gave the largest gain in flight so far ([[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]) | rules 23 to 27 of the process |

## Added from the review of all versions (2026-12-19)

| # | Change | Why | Judged by |
|---|---|---|---|
| 5 | **Each change in a comparison set of its own,** the strangers' clothes too | in version 3.7 the strangers' clothes and the cloth's look were in every new still and could not be told apart from the rest ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]) | a set with the old strangers against one with the new, same stills otherwise |
| 6 | The cloth's range from light to dark | the one look measure still short: 22% against the real 28%; real misses go with bright cloth and dark pictures ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]) | the count before training; paired stills first |
| 7 | Prints on strangers back to their earlier share (12 to 18% of the long-sleeved), on dark and other colours as well as blue | version 3.7 had 2% and takes white prints on dark tops for the shirt | row 1's test part |

**From what version 3.7 still misses on the real photos** ([[projects/drone/findings/finding-261-what-version-3-7-still-misses-on|finding 261]]):

| # | Change | Why | Judged by |
|---|---|---|---|
| 8 | **A stranger's crop with a piece of the wearer in it, kept as "not target"** (today the shared-crop rule leaves it out of training) | the strangers version 3.7 answers highest are often somebody with some of the blue shirt in their box | no render: cut again from the stills there are, a recipe with and without; real others let in |
| 9 | The wearer from behind at middle and far range, where only the sleeve lettering tells, and what the label rule calls such a crop | about 4 in 10 of the real crops no version finds are back views; under 200 px the torso classifier does not answer | the count below first; then a test part of back views by size |
| 10 | The wearer crouching, bending, sitting and climbing among things that hide part of them | about 1 in 6 of those crops; "hidden by an object" 67% found against 80% | the count below first |

**The count to make first, no render:** the 729 real crops of the wearer labelled by eye for view (front, side, back) and pose, as test labels only, so that misses can be counted by them and rows 9 and 10 sized.

**Before any render, on the stills there are:**

- The averaged main classifier with the new torso classifier through the node's chain and a set of flights. Averaged models found the wearer on 81% of the real photos and single runs on 57 to 79%; they locked poorly on the chain, but that was measured with the old torso classifier only ([[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]).
- How the run that flies is chosen: by rendered validation and simulated flights, not by the real clips that also judge it.

**What is kept from version 3.7's way of working:** stills added to the best set; one job a still; changes taken from gaps counted on the real crops; a calibration batch and the count before training; marks first, the real photos able to block; a comparison set and growth sets; averaged models for scoring.

**Left out:** more follow, close or beside stills (no gain of their own, finding 247), the sizes row and the shade of blue (failed before 3.7).

## For the owner

1. **Decided 2026-12-19:** version 3.7, all of it, is the base. It finds the wearer on 81.2% of the real photos against 69.0 (3.6) and 70.4% (3.2), and the whole does better than any part.
2. Open: when to start it, with which rows, and whether row 3 goes in.

Nothing in the drone's first flights waits for this version.
