---
title: >-
  S14: Gazebo has no print look-alike and an ideal camera
category: projects
tags: [drone, problem, simulator]
node: problem
id: S14
area: simulator
status: done
track: software
found_in: 2026-12-10
sources:
  - "conversation"
created: 2026-12-11T00:28:19Z
updated: 2026-12-11T09:24:05Z
summary: >-
  Gazebo has no print look-alike and an ideal camera
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# S14: Gazebo has no print look-alike and an ideal camera

## Problem and evidence

Gazebo's worlds have no person in the blue long-sleeve with another print, the look-alike the classifiers accept most often offline (31-35% for the adopted classifier, 70% for the version 3.5 pilot; problem C22), and Gazebo's camera is ideal (no noise, blur, exposure or compression; finding 27). So no round tests whether the lock follows that look-alike, and the lock is tuned on cleaner answers than the real camera will give (finding 109).

## Fix

Add the print look-alike as a walker that crosses the wearer in the look-alike world; add camera noise and blur to the Gazebo camera at the levels of the renders' camera effects until the AI Camera's own are measured (S5).

## Test and pass mark

Hover and follow sets with the print look-alike crossing: no wrong follow over 1 s; the adopted stack passes as before with camera noise on.

## History

- 2026-12-10: entered from the owner's question about Gazebo and the classifier (finding 109).
- 2026-12-11 03:50: built (the noisy camera option, the print look-alike figure and people set) and in round R027.
- 2026-12-11 04:30: done (round R027). The noisy camera (`SIM_CAMERA=profile_noisy`) changes nothing at 0.012; the print look-alike (`mpfb_print`) is now a Gazebo set, and its first flight exposed problem L12.
