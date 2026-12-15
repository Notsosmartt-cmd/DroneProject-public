---
title: >-
  R028: Doubt on regaining a track after a gap
category: projects
tags: [drone, round, logic]
node: round
id: R028
seq: 28
kind: logic
status: done
when: 2026-12-11 04:23-05:02
call: adopted (regain_doubt_s = 1.0); L12 done; a different fault found (L13)
prev: "[[projects/drone/rounds/R027-camera-noise-and-the-print-look-alike]]"
next: "[[projects/drone/rounds/R029-a-takeover-waits-for-the-empty-track]]"
sources:
  - "conversation"
created: 2026-12-11T09:24:05Z
updated: 2026-12-11T10:05:35Z
summary: >-
  Doubt on regaining a track after a gap
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R028: Doubt on regaining a track after a gap

## What changes and why

Problem L12 (round R027b): a locked track that waited through a gap was matched to the look-alike when both people came back into the picture, and its capped evidence held the wrong person for 7-9 s. New option `regain_doubt_s`: when the locked track has been unseen for at least that long and is matched again, its evidence falls to the doubt level. Off by default; here 1.0 s.

## How it is judged

`gt5_print_regain` against R027b (`gt5_print`, 3 of 5, 7.3 s and 8.7 s wrong): no wrong follow over 1 s. `gt5_regain` and `fol_r25_regain` against R025b and R025 (5 of 5, 3 of 3): no loss of the wearer after the gaps of an ordinary run (hides, turns out of the picture).

## What ran

Round `r028`, 04:23-05:02.

## Results

| set | result | wrong follow over 1 s | without the option |
|---|---|---|---|
| print look-alike crossing | 4 of 5 (46 of 47 crossings kept) | run 1: 7.1 s at 41 s (a takeover, not a start; L13) | R027b 3 of 5, 7.3 s and 8.7 s at the start |
| hover | 5 of 5 (53 of 54) | none (1.1 and 1.3 s stretches under the mark) | R025b 5 of 5 |
| 2.5 m follow | 3 of 3 lasting | one 1.0 s | R025 3 of 3 |

No run lost the wearer at the start (R027b: 2 of 5); ordinary gaps (hides, turns out of the picture) were re-found as before (59 of 59 within 3 s in hover).

## Call

Adopted: `regain_doubt_s = 1.0` in both config files. Problem L12 done. The one wrong follow left came from the walk-in takeover during a close crossing with the print look-alike, logged as found problem L13.

## Problems touched

## Outputs
