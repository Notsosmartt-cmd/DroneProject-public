---
title: >-
  Finding 183: Flight 13 replay and automatic hover with forward motor tilt
category: projects
tags: [drone, finding, audit]
node: finding
id: 183
number: 183
status: recorded
sources:
  - "data/flight-review-2026-12-13-2142/sitl13/results.csv"
  - "data/flight-review-2026-12-13-2142/log_13.ulg"
created: 2026-12-14T03:27:44Z
updated: 2026-12-14T03:28:51Z
summary: >-
  Flight 13 replay and automatic hover with forward motor tilt
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 183: Flight 13 replay and automatic hover with forward motor tilt

## What was found

Follow-up to [[projects/drone/findings/finding-182-thirdmanualflight-shows-a-throttle-reduction-before|finding 182]]. The stock power model with tilted rotors never lifted under log 13 controls. Scaling simulated thrust coefficient by 1.60 gave 0.78 m. At 1.48, two replays peaked at 0.33–0.34 m and 0.74–0.75 m/s vs real estimates ~0.35–0.37 m and 0.74 m/s. This fits one short segment. Peak nose-up pitch was only 3.1–3.3° vs real 19°. Keep the fit experimental.

| 1.48 model, two runs each | Result |
|---|---|
| Stabilized replay | 1.61–1.63 m from launch at 3.5 s |
| Same controls plus 10° equivalent nose-up input | 0.51–0.60 m at 3.5 s. Both came down. This was a stick bias in simulation, not a board offset. |
| PX4 automatic takeoff to 2.5 m | 1.44–1.48 m maximum horizontal excursion, settled near 10° nose up. Final two seconds mean distance 3–6 cm. |
| Same with MPC_XY_VEL_I_ACC 0.4 → 1.2 | 1.41–1.43 m peak. Last outside 20 cm at 6.64–7.18 s vs 8.98–10.34 s. Higher peak pitch and residual speed. Keep original gains. |

## Record

Data directory `data/flight-review-2026-12-13-2142/sitl13`. See README.md for scope and reproduction, comparison.png, controls.csv, results.csv, verify.txt, ULogs and individual traces. Twelve scored Gazebo runs, PX4 935addf1d6, private WSL network. Real manual inputs sampled ~5 Hz. Automatic tests separately used simulated position feedback. Nothing written to Pixhawk or production simulator.

## Leads to

Keep physical tilt and allocator axes together. No runway required, but takeoff can move sideways before position feedback corrects it. Altitude alone cannot stop this. Validate pitch response, ground contact and thrust curve on independent data, local position and height stability before automated flight. Do not tilt the calibrated sensor horizon to compensate.

Battery audit across logs 12–17 found 10 of 369 voltage samples above 12.7575 V, matching all 10 nonzero fault samples. PX4 battery.cpp compares against 3 × BAT1_V_CHARGED 4.05 × 1.05. BAT1_V_FILT was disabled. Log 13 at +1.45 s went 12.16 → 12.89 → 11.77 V. Only 14 and 15 logged explicit overvoltage messages. No cutoff in 13. This does not establish physical overcharge. Check power-module accuracy once against a simultaneous reference and investigate transients if steady readings agree. No further charger photos or warning threshold changes.
Recorded 2026-12-13T22:28:51.5788526-05:00
