---
title: >-
  Finding 198: Yaw checks of 13 December: motor mounts, photographs and three simulated cases
category: projects
tags: [drone, finding, audit]
node: finding
id: 198
number: 198
status: recorded
sources:
  - "conversation"
created: 2026-12-15T15:49:53Z
updated: 2026-12-15T15:49:53Z
summary: >-
  Yaw checks of 13 December: motor mounts, photographs and three simulated cases
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 198: Yaw checks of 13 December: motor mounts, photographs and three simulated cases

*Moved here unchanged on 2026-12-15 from [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|finding 160]], which had grown past one page. The times and files are as written then; nothing was measured again.*

## What was found

2026-12-13 follow-up — Correction to the 16:48 SITL results below: PX4's “Takeoff detected” event was not proof of liftoff. Reinspection of `vehicle_local_position_groundtruth` shows baseline, weak_m2 and uniform_forward5 z stayed approximately −0.03 to −0.04 m for the entire run. These were ground-interaction tests, not hover or sustained airborne flight. The previously quoted yaw comparisons remain recorded but cannot be interpreted as airborne yaw authority. No real-drone change was made.

2026-12-13 17:19 EST — Rechecked native `aligned.csv` signals after the owner reported a single −10° phone reading on a motor mount. If all thrust vectors are 10° forward of body vertical, ideal level-frame thrust has vertical fraction cos(10°)=0.9848 and horizontal fraction sin(10°)=0.1736; with vertical force equal to weight, horizontal force is approximately 0.176 times weight. These are geometry examples, not measured thrust, acceleration or flight prediction. Stable zero-horizontal-force hover would ideally require the frame pitched nose-up about 10°, ignoring drag and other forces. PX4 Stabilized centered roll/pitch commands body level; accurate rotor-axis allocation does not by itself command the compensating body attitude. PX4 guide: https://docs.px4.io/main/en/flight_modes/manual_stabilized_mc. During log 11 movie 116.23–116.81 s, logged pitch median +3.54° (12 samples, range +1.45–+3.90°), pitch input median 0% (3 samples). During log 8 movie 30.89–37.89 s, median pitch −1.99° (139 samples), pitch input 0% (35 samples). These descriptive values don't establish tilt-caused drift or zero-error hover: historical horizon offset, ground contact, estimator error and samples confound, with no valid XY for diagnosis. Throttle drop before log 11 descent and opposite yaw saturation in log 8 remain independently observed; no causal attribution to motor tilt established. Single mount and frame-relative direction and other three angles are unverified. The current rotor-axis parameters are configurable for multirotor in local PX4 v1.18 source but altering them alone cannot set a hover pitch target; no hardware writes were made. Earlier uniform 5° Gazebo rotor-link-pose run lacked independent confirmation of physical thrust-axis direction; 10° physics and allocator variants and input replay remain unrun.

2026-12-13 17:16 EST — Owner removed a motor and reports phone level on its mount reading −10°. This is a reported single mount reading; frame reference, phone orientation/sign, motor number, cross-axis component and the other three mounts remain unspecified. GetFPV's Lumenier-specific QAV250 angled extension product describes an optional machined aluminum 10° mount set: https://www.getfpv.com/multi-rotor-frames/lumenier-frames/legacy-lumenier-frames/qav-250/qav250-angled-motor-mount-extensions.html. Thus the magnitude is consistent with an available QAV250 part, not proof these mounts are that product, factory original, forward-oriented or all equally angled. Other racing-mount products offered 7° and 10°: https://www.flyingtech.co.uk/product/universal-racing-drone-7-10-tilt-angle-18-22xx-motor-mount/. The earlier 5° simulated model was an illustrative scenario, not a measured match; no 10° flight simulation has been completed. User's observation increases plausibility of deliberate tilt, so check frame-relative angles and direction of all mounts before adjusting any PX4 rotor axis. Previous level-horizon calibration referenced the airframe, not the motor plane. Old Betaflight/OpenPilot board-offset advice is not a validated PX4 procedure and should not be copied. No parameters changed.

2026-12-13 16:48 EST — Ran three isolated Gazebo Harmonic/PX4 SITL exploratory yaw cases using the estimated QAV250 model. Network and PID namespaces, separate PX4 working directories, headless/no-QGC operation; physical aircraft was not commanded. An initial startup failed to find the QAV250 SDF; a retry fixed the isolated model path. Startup logs `gazebo-yaw-*-startup*.log`. Baseline uses the project model; weak_m2 reduces Gazebo rotor_1 motorConstant by 50% (an artificial fault, not a claim about the real motor); uniform_forward5 rotates all four rotor link poses by 5° in the SDF (nominal test angle, not measured, and actual Gazebo thrust-axis behavior has not been independently verified). PX4 allocator retained vertical rotor axes in all runs. These are estimated geometry/inertia/thrust and simulated gains, not actual airframe values. `build_yaw_models.py` generates model copies; originals untouched. A private-loopback-only manual-control driver force-armed SITL and sent constant +0.45 yaw with throttle 0.48 after simulated startup; it did not replay the real flight's input sequence. Force arm was SITL-only and must not be used on hardware.

Analyzed ULogs `gazebo-yaw-baseline.ulg`, `gazebo-yaw-weak_m2.ulg`, `gazebo-yaw-uniform_forward5.ulg` with `analyze_gazebo_yaw.py`, summary `gazebo-yaw-comparison-2026-12-13.json`. During positive yaw input, median requested / measured body yaw rates in deg/s: baseline +28.87/+28.80; weak_m2 +28.98/+28.62; nominal uniform_forward5 +27.88/+30.76. Median motor commands in PX4 rotor order: baseline [0.641,0.615,0.552,0.510], weak [0.769,0.883,0.374,0.291], tilt [0.622,0.578,0.582,0.534]. All allocator-reported unachieved-torque fractions were 0 in these selected intervals; this is allocator-model feedback, not measured torque or proof of motor performance. Real log 8 movie 30.89–37.89s: +118.88/−203.36°/s medians and motor 2/4 at limits, allocator unachieved 35/35. Inputs, ground contact, rates, gains, real geometry and fault mechanisms differ; the SITL trials do not reproduce the real event or rule out a weak motor. No quantified ground-friction, individual tilt or full stick-trace replay scenario was run. Source code for PX4 multirotor uses configurable rotor thrust axes; rotor moment calculation includes position cross axis and reaction torque. Do not change real axis settings without measuring all motor directions and validating the sign/mapping.

2026-12-13 16:36 EST — Owner reports the motor mounts look symmetric and have always appeared slightly forward-tilted. New five photos archived in `wiki/projects/drone/original-chat-attachments/F19753C3-A6F7-4720-942A-3E45CF7F55E8/`; also inspected `build-photos/2026-11-21_183827_frame-overview-side.jpg` and `2026-11-21_184305_frame-front-loose-leads.jpg`. Photos do not provide a shared calibrated side view or reliable motor-plane references; no tilt angle, direction, equality, fault or design intent can be established. The owner's observation is not contradicted by an obvious individually bent motor. Current CA_ROTOR0–3_AX/AY/AZ = 0/0/−1; PX4 model assumes parallel vertical thrust in body coordinates and does not encode a measured forward tilt. No axis parameters changed.

Ran `data/flight-review-2026-12-12-1333/yaw_sensitivity_toy.py`; results `yaw-sensitivity-toy-2026-12-13.json`. This is a static assumed-geometry force/moment sensitivity calculation, not Gazebo or PX4 SITL: 0.1 m half-width, 0.015 m illustrative reaction coefficient, linear normalized command/thrust, equal 5° forward tilt as an example. Equal thrust and equal forward tilt cancel yaw moments in a symmetric model; one tilted motor or a motor assumed at half thrust changes yaw torque. Log-median commands in the idealized model suggest a corrective torque but cannot explain observed opposite rotation without external moments or model errors. No scenario identifies an actual weak motor, proves tilt, estimates its angle, or establishes the spin's cause. Ground contact and control dynamics are not modeled. Gazebo SITL yaw experiments remain unrun; QGC is connected to a real vehicle and simulator/vehicle separation must be ensured before starting a simulation. Propellers are visibly installed in new photos, so don't assume they remain removed for future bench testing.

## Record

The files are named in the text above.

## Leads to

[[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|finding 160]].
