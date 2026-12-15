---
title: >-
  R027: Camera noise and the print look-alike in Gazebo
category: projects
tags: [drone, round, logic]
node: round
id: R027
seq: 27
kind: logic
status: done
when: 2026-12-11 03:36-04:23
call: noise changes nothing; the print look-alike exposes a fault at the start (L12), fixed in R028
prev: "[[projects/drone/rounds/R026-far-walkers-behind-the-wearer-are-not]]"
next: "[[projects/drone/rounds/R028-doubt-on-regaining-a-track-after-a]]"
sources:
  - "conversation"
created: 2026-12-11T08:36:54Z
updated: 2026-12-11T09:24:05Z
summary: >-
  Camera noise and the print look-alike in Gazebo
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R027: Camera noise and the print look-alike in Gazebo

## What changes and why

Problem S14: Gazebo's camera was ideal and no walker wore the print look-alike, the two things the offline and video tests say matter most. A simulator change, so it is a round of its own and the baseline is flown again inside it: the same sets with the camera clean (R025b, R025, R011/R014) are the comparison.

- `run_sim.sh` takes `SIM_CAMERA=profile_noisy`: the profile's camera with Gazebo's Gaussian sensor noise (`CAM_NOISE`, default 0.012 of full scale, about 3 of 255 levels, the middle of the renders' 0.5-10). Blur and compression are not modelled.
- A new figure, `actor_mpfb_print` (`export_shirt_person.py --figure printlook`: the same blue cloth with another white print, role `print_long`), and a people set `mpfb_print` in which it is the crosser.

## How it is judged

With noise, the adopted stack from the config (`gt5_noise`, `gt5_look_noise`, `fol_r25_noise`) against the same sets without (R025b hover 5 of 5, R014 look-alike 5 of 5, R025 follow 3 of 3): passes, crossings kept, wrong follows over 1 s. The print look-alike crossing (`gt5_print`, flown once the figure is exported): no wrong follow over 1 s.

## What ran

Rounds `r027` (03:36-04:13; the logs confirm "with Gaussian noise 0.012") and `r027b` (04:13-04:23, the print look-alike).

## Results

| set | result | wrong follow over 1 s | clean camera, same set |
|---|---|---|---|
| hover with noise | 4 of 5 (crossings 43 of 44) | run 2: 2.7 s at the start | R025b 5 of 5 |
| look-alike world with noise | 5 of 5 (53 of 55) | none | R014 5 of 5 |
| 2.5 m follow with noise | 3 of 3 lasting | one 1.1 s | R025 3 of 3 |
| print look-alike crossing (clean camera) | 3 of 5 (33 of 33 crossings kept) | runs 2 and 4: 7.3 s and 8.7 s on the look-alike | first flight |

Classes while seen are the same with and without noise (65 / 0 / 35%). Against the print look-alike, sides and fronts read "target" only on the wearer (99-100%) and backs "can't tell" (96%): the classifiers told them apart at every crossing.

The two wrong runs, read frame by frame: the lock was made on the wearer within 0.7 s; at 2.6-3.9 s the wearer and the look-alike, walking side by side, both left the picture; the locked track waited through the gap, and when the look-alike came back first (4.3 s) the tracker matched it to the wearer's track. The track's evidence was at its cap of 20, so it took 7-9 s of "not target" answers to drop it.

## Call

Camera noise at this level changes nothing; the noisy camera stays an option (`SIM_CAMERA=profile_noisy`). The print look-alike crossing exposed a real fault at the start of a run, problem L12: a fix (doubt on regaining a track after a gap) flies in R028.

## Problems touched

## Outputs
