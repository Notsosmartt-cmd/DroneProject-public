---
title: >-
  Finding 125: First manual flight lifted briefly and could not sustain hover
category: projects
tags: [drone, finding, audit]
node: finding
id: 125
number: 125
status: recorded
sources:
  - "conversation"
created: 2026-12-11T18:12:46Z
updated: 2026-12-11T18:12:46Z
summary: >-
  First manual flight lifted briefly and could not sustain hover
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---


# Finding 125: First manual flight lifted briefly and could not sustain hover

## What was found

On 2026-12-11 the owner attempted manual flight indoors with the Pi unpowered. The owner reports a brief liftoff of a few inches, no sustained hover, several tips, and propellers touching and temporarily stopping against the carpet. The owner could rotate the aircraft. The propellers subsequently felt fine to the owner; this is not a quantified damage inspection.

The 47.46 s video shows movement and rotation at or very near the floor; the camera cannot independently quantify the brief height. Its timestamps are not synchronized to the ULogs. Two ULogs were downloaded: the short attempt spans 10.53 s; the longer spans 42.60 s. PX4 recorded takeoff events, but its land detector cannot by itself prove actual clearance. In the longer attempt Stabilized changed to Altitude at +21.3 s; kill was engaged at +36.6 s, physical output signals subsequently went to disarmed values, and disarm was logged at +41.6 s.

Horizontal local position remained invalid in the longer log, and there was no valid downward-distance measurement. No reliable indoor flight path or height can be reconstructed. The reasons for the tipping and failure to hover remain unresolved; see [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]].

## Record

- Original video: `G:/DroneProject/FirstManualFlight.MOV`.
- Original evidence and review copies: `G:/DroneProject/data/first-flight-review/`, including `log_6_2026-12-11-12-45-30.ulg`, `log_7_2026-12-11-12-46-18.ulg`, `report.md`, `flight-data.png`, and stills at 7, 15, 20, 25, and 38 s.
- Eight logs were listed in QGroundControl: IDs 0–7, of which IDs 6 and 7 were the December 11 attempts. The originals remain on the Pixhawk microSD under `/fs/microsd/log/2026-12-11/`.

## Leads to

[[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|Motor and yaw findings]] · [[projects/drone/findings/finding-127-first-flight-battery-telemetry-showed-voltage|battery telemetry]] · [[projects/drone/drone-build-tracker|construction record]].
