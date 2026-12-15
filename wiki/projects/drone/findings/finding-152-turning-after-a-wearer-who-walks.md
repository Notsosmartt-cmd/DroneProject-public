---
title: >-
  Finding 152: Turning after a wearer who walks past makes the follow last at the speed the Pi has
category: projects
tags: [drone, finding, audit]
node: finding
id: 152
number: 152
status: recorded
sources:
  - "conversation"
created: 2026-12-12T13:47:07Z
updated: 2026-12-12T13:47:07Z
summary: >-
  Turning after a wearer who walks past makes the follow last at the speed the Pi has
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 152: Turning after a wearer who walks past makes the follow last at the speed the Pi has

*2026-12-12 05:55-08:46, rounds `pi_tuned`, `pi_turn` and `pi_turn_brake`: the camera turned upright at 22 degrees, 2.0 m up, 2.5 m behind, 100 s each; a picture every 0.31 s with 0.3 s of delay, the best the Pi gave with everything running ([[projects/drone/findings/finding-149-with-everything-running-the-pi-sees|finding 149]]). Problem F15.*

## What was found

| | GPS | lasted | in band | nearest |
|---|---|---|---|---|
| hover when the wearer is lost, stop after 3 s | on | 0 of 2 | 55% | 1.01 m |
| the same | off | 0 of 2 (no lock to start with) | - | - |
| **turn after them (45 degrees a second, 6 s)** | on | **8 of 8** | 66% | 1.06 m |
| **the same** | off | **4 of 4** | 60% | 1.02 m |

- In every flight the wearer left the side of the picture twice, at about 42 and 60 s, where they turn round and walk past the drone; the drone had them again 0.6 to 1.1 s later each time. Never locked on anyone else.
- Eight of the twelve also had `follow_brake_closing` on (4 with GPS, 4 without); the four with GPS and without it did the same.
- **The slower pictures still cost something:** in band 66% against 76% at a picture every 0.13 s, and the nearest approach is close to the 1.0 m mark.
- One course, one wearer, one other person in another colour, nothing to hide behind. The turn is towards the side they left by; a wearer hidden in the middle of the picture is waited for, as before.

**Adopted in both config files:** `lost_turn_deg_s` 45, `lost_stop_s` 6, `follow_max_age_s` 1.0, `vision_max_age_s` 0.8, `tracker_first_miss_gate_h` 0.4. Being checked with other people about (round `turnreg`: the hover course, the print look-alike, the 2.5 m follow).

## Record

- `sim/flights/places/pi_tuned/`, `pi_fullload2/`, `pi_turn/`, `pi_turn_brake/`; `tools/audit/results/follow_places/`.

## Leads to

[[projects/drone/problems/F15-the-drone-hovers-when-the-wearer-walks|F15]]; more pictures a second ([[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]).
