---
title: >-
  C30: Nobody in the stills wears a patterned top that is not blue
category: projects
tags: [drone, problem, data candidate]
node: problem
id: C30
area: data candidate
status: waiting
track: software
found_in: version 3.7's training
blocked_by: "D1"
sources:
  - "conversation"
created: 2026-12-18T22:44:23Z
updated: 2026-12-19T13:43:49Z
summary: >-
  Rendered strangers wear plain or blue tops only, so a bold light pattern has only been seen on the shirt itself
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# C30: Nobody in the stills wears a patterned top that is not blue

## Problem and evidence

- Every stranger in versions 3.2 to 3.7 wears a plain coloured top, or a blue one, plain or with another print (`env_render.py`, roles `color`, `blue_*`, `navy_long`, `print_long`). A bold light pattern has therefore only ever been seen on blue.
- On the real clips the torso model calls one person's brown fleece with a white pattern the shirt on 80% of 151 crops, and version 3.7's runs answer "can't tell" on 1 to 56% of them ([[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]], 2026-12-18).

- A dark sweater with a white graphic is called the shirt by version 3.7's runs on 31 of 40 looks (version 3.2: 9), a dark hoodie with a white print on the back on 15 of 40 (3). These are the shirt model's own answers, people 62 to 83 px tall (finding 243, point 7).

Three garments in one day's footage: it shows a gap in the stills, not how often it matters. The clips stay a reference; nothing is copied from the garments.

The measurements: [[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]].

## Fix

Some of the strangers in tops with a bold light pattern on another colour (stripes, checks, knitted bands, large letters or pictures), all over the top and on the chest only.

## Test and pass mark

Its own part of the next version's test: strangers in patterned tops, at least 150 crops, wrong accepts no higher than for plain tops, with no loss on the wearer.

## History

- 2026-12-18: opened while looking for the reason version 3.7 misses its mark on the node's chain.
- 2026-12-20 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): one weakness with [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]: the rendered look-alike in another print is let in 12.5% by three versions alike. A test on the stills there are: the crops of strangers with another print weighted up in a recipe.
