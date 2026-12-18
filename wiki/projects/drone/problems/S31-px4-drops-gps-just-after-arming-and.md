---
title: >-
  S31: PX4 drops GPS just after arming and the failsafe lands the simulated take-off
category: projects
tags: [drone, problem, simulator]
node: problem
id: S31
area: simulator
status: done
track: software
found_in: S28
sources:
  - "conversation"
created: 2026-12-16T00:24:56Z
updated: 2026-12-18T10:26:58Z
summary: >-
  PX4 drops GPS just after arming and the failsafe lands the simulated take-off
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# S31: PX4 drops GPS just after arming and the failsafe lands the simulated take-off

## Problem and evidence

Trial take-off of 2026-12-15, 19:16, on the second PX4 build with its "open sky" GPS (preset 1, speed accuracy 0.4 m/s) and the Pixhawk's saved settings:

- On the ground GPS passed PX4's checks with a sideways drift of 0.08 m/s; the limit is 0.1 (`EKF2_REQ_HDRIFT`). The height drift had failed its own limit a few times before (0.2, `EKF2_REQ_VDRIFT`).
- 1.4 s after arming, still on the ground, the checks no longer passed and PX4 stopped using GPS.
- 5.5 s after arming, at 0.9 m, its position was declared lost. The failsafe brought the drone down with no sideways control: 3.7 m from where it started, at 1.3 m/s sideways when it touched.

The real drone has the same limits. Its GPS was accepted in 2 of 27 indoor logs ([[projects/drone/findings/finding-193-gps-position-was-accepted-in-2|finding 193]]); outdoors there is no log.

## Fix

First idea: raise the two drift limits (0.3 and 0.5 m/s), so that a receiver that wanders a little is kept. The limits are there to keep a bad position out, so the raised ones have to be flown with the worse GPS presets too.

## Test and pass mark

Ten take-offs, `tools/one_button/cases/gps1.json`: five with the saved limits, five with the raised ones. Pass: no failsafe in the climb or the hover in any of the five, and the marks of [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]] met as often as with the perfect GPS.

## History

- Found 2026-12-15 in the trial flights of S28; part of S28's GPS fault.
- 2026-12-15, 21:10: ten take-offs flown ([[projects/drone/findings/finding-208-with-a-gps-that-wanders-like|finding 208]]). With the raised limits all five armed at the second press and none ended in the failsafe; with the saved ones two of five needed seven or eight presses, and one of those hit the failsafe at once. The height failed in all ten, which is another fault (S28).
- 2026-12-15, 22:40: with the raised limits 18 of 18 take-offs armed by the second press and none met the failsafe ([[projects/drone/findings/finding-210-three-settings-stop-the-slide-and|finding 210]]). With the saved limits 3 of 15 were lost to it.
- 2026-12-18: **closed.** The raised limits (0.3 and 0.5 m/s) are in the take-off package. Pass mark: no failsafe in the climb or the hover: none in 18 of 18 (finding 210), all of the 60 mixed take-offs landed as asked ([[projects/drone/findings/finding-214-the-take-off-only-has-to|finding 214]]), and no failsafe message in the 36 take-offs with a follow of `walk17`, `walk29` and `line3`. The real receiver outdoors has no log yet; the flight card waits for GPS to be accepted before the press.
