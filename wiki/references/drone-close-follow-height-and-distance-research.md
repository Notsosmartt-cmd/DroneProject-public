---
title: >-
  Close follow: how others hold distance and height (web research)
category: references
tags: [drone, follow, height, distance, research]
relationships:
  - target: "[[projects/drone/problems/F1-the-follows-limits-were-set-for-9]]"
    type: related_to
  - target: "[[projects/drone/problems/F4-at-2-m-up-the-height-rests]]"
    type: related_to
sources:
  - "https://docs.px4.io/main/en/flight_modes_mc/follow_me"
  - "https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf"
  - "https://arxiv.org/abs/2204.10540"
  - "https://arxiv.org/abs/2302.02121"
  - "https://dl.djicdn.com/downloads/neo/20240905/DJI_Neo_User_Manual_v1.0_en.pdf"
  - "https://support.skydio.com/hc/en-us/articles/4407844878363-Understanding-the-Skydio-2-2-Height-Floor"
created: 2026-12-10T04:27:50Z
updated: 2026-12-10T04:27:50Z
summary: >-
  What PX4's own follow mode, consumer follow drones and person-following papers do about follow distance and low height, read 2026-12-09, and what each suggests for the close follow at 2.5 m behind and 2 m up.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Close follow: how others hold distance and height

Read on 2026-12-09 for the close follow ([[projects/drone/plan/follow-goal|the follow goal]]: about 2.5 m behind at 2 m up). Only the PX4 follow-mode page was read in full; the other entries are from search summaries of the pages named, so check a figure at its source before relying on it. Nothing here has been tried on this project unless a round is named.

## What others fly

| Who | Distance from the person | Height | Note |
|---|---|---|---|
| PX4 Follow-Me mode (GPS position sent by a phone) | default 8 m, minimum allowed 1 m; the page advises more than 12 m | default and minimum 8 m above the take-off point | the page gives the reason: a 3-5 m position bias between the two GPS receivers. No obstacle avoidance |
| DJI Neo (camera tracking; its manual, people) | 2-7 m, best 2-5 m | 0.5-5 m, best 0.5-3 m | a palm-sized drone with full prop guards |
| DJI Flip (its manual, people) | 2-10 m, best 2-7 m | 0.5-10 m, best 0.5-5 m | prop guards |
| Skydio 2/2+ (support pages) | tracks best at 5-7 m | keeps at least 2.4 m (8 ft) above the tracked person | the height floor is on by default |

Reading: a follow by GPS cannot be close, which is why PX4's own mode is far and high; a close follow has to measure the person with the camera, as this project does. 2.5 m behind is inside the range the small camera-follow drones use. The ones that fly at head height or below are small and guarded; the larger one keeps well above the head.

## Distance: options

1. **A range that survives a cut-off person.** Close in, the frame cuts the feet or the head. A person-following system for ground robots ("Following Closely", arXiv 2204.10540) ranges from the person's **width**, treating them as a cylinder of known radius, because the width stays visible at close range where the full body does not. A second paper by the same group (arXiv 2302.02121) lets **each visible joint** give its own position estimate when part of the body is out of view; that needs a pose model, which the Pi would have to run. This project ranges from the feet row, checked against the body height, and since [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]] from the head row when the feet are cut ([[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]).
2. **A target model that knows about stopping.** The follow law fits a straight line over 1.5 s, so a person who stops still has a walking speed in the fit. The standard answer for walkers who stop and start is a filter that runs a stationary model beside a constant-velocity one and switches between them (an interacting-multiple-model filter; several pedestrian-tracking papers use exactly that pair). A cheaper form is what [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]] built: drop the fitted speed once inside the set distance.
3. **The control law itself.** The common design in the papers found is the one already here: the distance error sets a bounded forward speed, the box's offset from the picture's centre sets a bounded turn rate. One thesis smooths the box size with a Kalman filter before the distance is taken from it. To remove the 0.4 m the drone hangs back ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]), the usual tools are a smaller dead band and a slow integral term on the distance error.

## Height: options

1. **What the autopilot can do with the sensors on board.** PX4's estimator takes one long-term height reference (`EKF2_HGT_REF`): outdoors its documentation uses the GPS height and corrects the barometer's drift against it. Near the ground the propellers' air raises the pressure under the drone and the barometer reads low; `EKF2_GND_EFF_DZ` is the documented remedy, set from the dip seen in a take-off or landing log. One forum report puts the vertical wander of a GPS-referenced hover at 0.5-1 m without RTK. That is the size of the margin over a person's head at 2 m up, so the barometer and GPS alone are not enough.
2. **Height from the picture** (no new part): the papers that locate a person with one camera use the pinhole model with either the person's height or the camera's height known. With the wearer's height known, the head and feet rows give the camera's height over the feet; this is [[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]'s fix. It works only while the whole person is in view.
3. **A downward range sensor** (a new part, so the owner's call; the later checkpoints are meant to add no sensors): PX4 documents holding height over the ground with one (`MPC_ALT_MODE` terrain hold, which it prefers to range aid) and warns that range sensors read badly over uneven ground such as trees, and that the height can jump when flying over objects.
4. **More room over the head** (no new part): flying a little higher with a little more tilt. The larger consumer follow drone keeps 2.4 m above the person. Not tried here.

## What this suggests for the project

- Keep the camera-based follow; a GPS-based one cannot hold 2.5 m.
- Distance: add the width as a third range when the frame cuts the person; replace the straight-line fit with a stop-aware filter; tune the dead band and add a slow integral term at the one working distance ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]], [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]).
- Height: build the height-from-the-picture check ([[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]) and set the estimator's reference and ground-effect values on the real drone from its first hover logs; treat a range sensor as the fallback the owner decides on.
- Guards: every drone found that follows this close at head height is small and guarded ([[projects/drone/problems/F7-bare-props-close-to-the-wearer|F7]]).

## Sources

- PX4 Guide, Follow-Me Mode (Multicopter): https://docs.px4.io/main/en/flight_modes_mc/follow_me (read in full 2026-12-09)
- PX4 Guide, Using PX4's Navigation Filter (EKF2): https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf (search summary)
- PX4 forum, tuning `EKF2_GND_EFF_DZ`: https://discuss.px4.io/t/tuning-ekf2-gnd-eff-dz-ground-effect-dead-zone/24096 (search summary; anecdote)
- Autonomy Park wiki, example parameters for PX4: https://autonomypark.org/robots/quadcopters/homebrew/case-studies/example-parameters-for-px4-main/ (search summary; the 0.5-1 m figure is one builder's report)
- "Following Closely: A Robust Monocular Person Following System for Mobile Robot": https://arxiv.org/abs/2204.10540 (search summary)
- "Robot Person Following Under Partial Occlusion": https://arxiv.org/abs/2302.02121 (search summary)
- "Monocular Localization of a moving person onboard a Quadrotor MAV": https://www.researchgate.net/publication/282990309_Monocular_Localization_of_a_moving_person_onboard_a_Quadrotor_MAV (search summary)
- "Estimation and Tracking of a Moving Target by Unmanned Aerial Vehicles": https://arxiv.org/abs/1906.02573 (search summary; target speed fed forward from a filter)
- "Evaluation of multiple motion models for multiple pedestrian visual tracking": https://www.semanticscholar.org/paper/e8907bb8aa93089f55dff49d2445eaf4b7f4efbc (search summary)
- DJI Neo user manual v1.0: https://dl.djicdn.com/downloads/neo/20240905/DJI_Neo_User_Manual_v1.0_en.pdf (search summary)
- DJI Flip user manual v1.0: https://dl.djicdn.com/downloads/DJI_Flip/UM/DJI_Flip_User_Manual_v1.0_en.pdf (search summary)
- Skydio support, the Skydio 2/2+ height floor: https://support.skydio.com/hc/en-us/articles/4407844878363-Understanding-the-Skydio-2-2-Height-Floor (search summary)
