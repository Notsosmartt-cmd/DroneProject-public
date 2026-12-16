---
title: >-
  D14: The scoreboard has no real crops labelled by what they show
category: projects
tags: [drone, problem, data]
node: problem
id: D14
area: data
status: done
track: software
found_in: the flight and footage review of 2026-12-15
sources:
  - "conversation"
created: 2026-12-15T17:06:10Z
updated: 2026-12-16T05:07:11Z
summary: >-
  The scoreboard has no real crops labelled by what they show
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# D14: The scoreboard has no real crops labelled by what they show

## Problem and evidence

`tools/audit/scoreboard.py` scores real crops only from the footage of 2026-12-03: 253 crops of the wearer alone, labelled by who it is. The 202 crops reviewed from the footage of 2026-12-12 (69 target, 80 not target, 53 can't tell; six clips with other people in them) are labelled by what they show, as versions 3 on are, but are not a registered pool and not on the scoreboard. The shirt model agreed with 132 of them ([[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|finding 166]]); 4,493 more proposals are unlabelled.

## Fix

Register them in `sim/shirt_render/data_pools.json` as a frozen pool, reference only: never in a training split, and marked as one day and one reviewer who could see the model's answers. A scoreboard column for them at the threshold picked on validation. More of the 4,493 labelled without the model's answer in view, and the 53 "can't tell" looked at a second time.

## Test and pass mark

`pools.py` refuses the pool in any training recipe. The scoreboard prints the column for the saved version 3.2 and 3.5 checkpoints, and gives 132 of 202 for version 3.2 a, seed 2.

## History

- Found 2026-12-15 while the work order was checked against the flight and footage review. Not weighed against the list yet.
- 2026-12-15, later: counted ([[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]]'s script): 202 of 4,695 people found are labelled (4.3%). Of the 4,493 others, 455 wear a mainly blue top and 829 have some blue; the rest can be marked not target by colour and spot-checked. Not labelled at all: which box is the wearer in each second of a clip, and the 242 frames where nobody was found.
- 2026-12-15, later: done at the owner's request: every crop labelled and both sets registered as test-only pools ([[projects/drone/findings/finding-204-the-real-footage-is-labelled-4|finding 204]]). Left: the scoreboard column. The saved answers of one model are already counted in [[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]].
- 2026-12-15, 23:26: the column is built and printed for versions 3.2, 3.3 and 3.5 (`scoreboard.py real`); `pools.py` refuses both pools in training. The "132 of 202" check was not run: those crops have been labelled again since.
