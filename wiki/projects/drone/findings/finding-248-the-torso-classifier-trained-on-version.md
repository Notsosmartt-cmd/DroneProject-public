---
title: >-
  Finding 248: The torso classifier trained on version 3.7's stills mends the chain: one pair passes the mark for the drone
category: projects
tags: [drone, finding, audit]
node: finding
id: 248
number: 248
status: recorded
sources:
  - "conversation"
created: 2026-12-19T03:13:32Z
updated: 2026-12-19T03:13:32Z
summary: >-
  With the new torso classifier version 3.7's five runs are on the wearer 64.9% and on strangers 43 s on average (60.4% and 86 s with the old one), run 3 passes with 68.5% and 34 s, today's main classifier gets 68.3% and 29 s; but on the real photos the wearer is found 3.0 points less often, a miss of mark 2
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 248: The torso classifier trained on version 3.7's stills mends the chain: one pair passes the mark for the drone

## What was found

[[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]]'s fix, asked for by the owner on 2026-12-18: the torso classifier trained again (`cls_torso2_128`) on its old crops and upper-body crops cut from the stills of versions 3.6.2 and 3.7, no render. Marks written before anything was cut: `sim/shirt_render/synthetic_data/torso2_2026-12-18_upper_body/MANIFEST.md`.

| Mark | Result |
|---|---|
| 1. Rendered test people close up | **met:** the wearer from behind 65.8 to 91.5% (+25.7, 20 to 32), strangers 1.9 to 1.8%. The control (old crops, new validation) stays at 65.7% |
| 2. Real photos close up: no clear loss | **missed as written:** the wearer 70.2 to 67.2% (−3.0, −5.6 to −0.5); strangers taken for the wearer 9.3 to 4.4% (−4.9, −10.7 to −1.3) |
| 3. The node's chain, five pairs | **met:** 64.9% and 43 s on average (at least 62.6%, at most 44 s) |
| 4. One pair fit for the drone | **the chain half met by one pair:** run 3 with 68.5% and 34 s (at least 67.7%, at most 35 s). The simulated follow flights are not flown |

**The chain, the real clips of 2026-12-12** (a reference; the torso run was picked on rendered validation crops):

| Main classifier | Old torso classifier | None | **New** |
|---|---|---|---|
| **Today's (3.2 run 1)** | 67.7%, 29 s | 66.9%, 29 s | **68.3%, 29 s** |
| 3.7 run 1 | 54.5%, 149 s | 61.3%, 63 s | 62.7%, 62 s |
| 3.7 run 2 | 59.0%, 48 s | 59.5%, 44 s | 61.5%, 44 s |
| 3.7 run 3 | 66.9%, 46 s | 66.1%, 34 s | **68.5%, 34 s** |
| 3.7 run 4 | 62.8%, 87 s | 64.6%, 33 s | 66.9%, 34 s |
| 3.7 run 5 | 59.0%, 101 s | 61.5%, 45 s | 64.9%, 40 s |
| **3.7, mean** | 60.4%, 86 s | 62.6%, 44 s | **64.9%, 43 s** |

1. **The patterned fleece is no longer the shirt:** the pairs call it "target" on 0 to 13 of 151 looks, though no rendered stranger wears such a top. [[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]] gives what the old torso classifier did.
2. **The gain is in strangers refused and in the close back view,** not in the real photos of the wearer. By itself the old one calls 29.6% of real strangers the wearer, the new one 5.7%; it finds the wearer on 50.8% against 69.3%.
3. **What is left is the main classifier's own:** version 3.7 is still longer on strangers than today's model, on white prints on dark tops ([[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]]).

## What this does not show

- That run 3 is better than today's main classifier: 0.2 points more on the wearer, 5 s more on strangers, and it is the best of five on these same clips.
- The follow itself: the close back view in flight is Gazebo's to show (mark 4), the torso classifier's reason to exist ([[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|R014]]).
- The other four torso runs on the chain: only run 3 of them went through it.

## Record

- 2026-12-18: cut 20:39 to 20:43, trained to 21:09, scored 21:13 (`tools/audit/results/2026-12-18/torso2_pair.txt`), the chain 21:42 to 22:12 (`torso2_real_chain.log`, `torso2_real_chain_p.log`; build `shirt_node_first23`). `tools/chain_torso2.sh`, `tools/audit/torso_pair.py`.
- Model: `sim/shirt_render/runs/audit/scoreboard/cls_torso2_128/seed3`.

## Leads to

- The owner's word on mark 2: whether the loss of 3 points on the wearer stops the new torso classifier, when it takes half as many strangers for the wearer.
- With a yes: the close follow and the look-alike crossings in Gazebo, today's main classifier and version 3.7's run 3, each with the new torso classifier.
- The main and the torso classifier are trained from the same stills and tested as a pair from now on.
