---
title: >-
  Finding 185: Cross-flight Gazebo model and Altitude mode drift tests
category: projects
tags: [drone, finding, audit]
node: finding
id: 185
number: 185
status: recorded
sources:
  - "data/flight-review-2026-12-13-2142/altitude/altitude.csv"
created: 2026-12-14T03:40:25Z
updated: 2026-12-14T03:42:42Z
summary: >-
  Cross-flight Gazebo model and Altitude mode drift tests
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 185: Cross-flight Gazebo model and Altitude mode drift tests

## What was found

Created sim/gazebo/variants/qav250_flight13/qav250/model.sdf without changing the default. Nominal mass ~730 g from the archived component budget in docs/archive/UNDER_600_BUILD.md. Its line items total 682 g with a 122 g pack. Replacing that with a [156 g Tattu](https://equipmentcity.net/catalog/TA-45C-1800-3S1P-XT60) gives 716 g before uncertainty in camera and fittings. The previous full build estimate was 730 g. No scale or measured thrust. Video and acceleration constrain force per mass, not either separately.

## Record

16 Gazebo runs in data/flight-review-2026-12-13-2142/altitude/. See scores.txt, hashes.txt, README.md, altitude.csv and review.png. Each replay used its recorded controls and flight tuning, including vertical allocator for log 11 and tilted allocator for 13. Both models have real-world assumed 10° forward rotor geometry.

| Effective coefficient vs original | Log 11 first peak climb m/s | Log 13 first peak climb m/s |
|---|---:|---:|
| Recorded | 0.68 | 0.74 |
| 1.20 | 0.62 | 0.012 |
| 1.30 | 1.59 | 0.15 |
| 1.48 | 2.72 | 0.70 |

The 1.48 profile reached 0.30 m vs ~0.36 m estimated on log 13. It failed cross-validation on log 11. Treat as an experimental profile. Changing mass alone cannot justify the difference. Verify motor response, contact and pitch with independent data.

Two short Altitude trials barely rose and did not acquire GPS while armed. Eight longer trials compared two height references and a synthetic pitch offset twice each. During late GPS acquisition four GPS-reference runs had an armed z reset, four baro-reference runs had none. No real offset injection. At 4.5 s with centered pitch, simulated displacement 3.18–3.31 m fell to 0.85–0.88 m with pitch offset. By 6 s even the offset cases drifted 1.77–1.80 m. These are simulator values only.

## Leads to

Altitude mode cannot hold XY. Keep board level, no permanent RC trim. Do not attempt a confined hover. Validate independent position and height before automated flight. [[projects/drone/findings/finding-184-gps-height-reset-and-voltage-filter|Sensor audit]].

Recorded 2026-12-13T22:42:42-05:00. No real aircraft writes.
