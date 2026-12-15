---
title: >-
  R025: The node on its config files alone
category: projects
tags: [drone, round, logic]
node: round
id: R025
seq: 25
kind: logic
status: done
when: 2026-12-11 01:58-02:35
call: the config files fly the adopted stack; P6 done
prev: "[[projects/drone/rounds/R024-the-persons-speed-kept-while-it-rises]]"
next: "[[projects/drone/rounds/R026-far-walkers-behind-the-wearer-are-not]]"
sources:
  - "conversation"
created: 2026-12-11T06:58:04Z
updated: 2026-12-11T07:21:48Z
summary: >-
  The node on its config files alone
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R025: The node on its config files alone

## What changes and why

Problem P6: the adopted vision stack was only in the test scripts' arguments; the node's config files said colour. Both files now hold it (finding 117). This round flies the node with no model or rule arguments at all, so what it flies is what the drone's config would fly.

## How it is judged

Sets `conf_hover` (5 runs) and `conf_follow` (3 runs, the config's own follow limits): the logs name the shirt and torso models and the 640 px detector; hover and follow match R014 and R020b (hover 4-5 of 5; the follow lasting 3 of 3 with no wrong follow over 1 s).

## What ran

Round `r025`, 2026-12-11 01:58-02:20 (`tools/audit/results/2026-12-10/chain_r025/`). The follow set's log names the adopted stack ("detector ... 640 squeeze; identity classifier"); the hover set's names "identity colour": `tools/scene_phase6.sh` put `identity=colour` in front of every hover run. That line is removed (a set that wants the colour check now asks for it) and the hover set flies again as `r025b`. The node was rebuilt at 02:24 during `r025b` with a new option that is off by default (R026), so its runs fly the same rule.

## Results

- **conf_follow (the adopted stack from the config):** 3 of 3 runs lasted (124, 101, 155 s on target), one 1.0 s tracker switch in run 2 (the known residual at the course's crossing), worst offset 0.50-0.93; classes while seen 49 / 0 / 51%, as R020b and R021b.
- **conf_hover again (`r025b`, 02:21-02:35, the adopted stack):** 5 of 5, crossings kept 54 of 55, backs held 20 of 20, no switch; classes while seen 64 / 0 / 35% (sides 100% target, backs 96% can't tell), as R011 and R014.
- **conf_hover first try (flew the colour check, see above):** 4 of 5; run 5 stopped 3 s after the start with 1.1 s on the wrong person, the early-start stop of problem L11 seen in a hover set too.

## Call

The node started from its config files alone flies the adopted stack: hover 5 of 5 and the follow 3 of 3, as with the test scripts' arguments. Problem P6 is done.

## Problems touched

## Outputs
