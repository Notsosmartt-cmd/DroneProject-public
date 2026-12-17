---
title: >-
  The software work order: what an agent can close
category: projects
tags: [drone, plan]
node: plan
id: work-order-software
status: current
replaces: "the software lines of the single work order of 2026-12-09"
sources:
  - "conversation:2026-12-09"
created: 2026-12-10T04:41:44Z
updated: 2026-12-13T03:07:45Z
summary: >-
  The ordered list of open software work. The Ready section is what an agent can start now; the two waiting sections are software that needs the owner's yes or a piece of hardware first.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# The software work order

**Status:** current. Parent: [[projects/drone/plan/work-order|the work order]] (the rules). The other list: [[projects/drone/plan/work-order-hardware|the hardware work order]]. How a line is worked: [[projects/drone/plan/iteration-loop|the iteration loop]]. The same list from the tool: `python -I tools/wiki_nodes.py list --ready`.

## Ready

An agent can start any of these now, in this order. None needs the drone, the camera, a purchase or the owner's yes.

1. **The close follow at 2.5 m behind, 2 m up** ([[projects/drone/plan/follow-goal|the follow goal]]): hold the distance ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]), the gap when the person stops (done 2026-12-12 at this distance), turn fast enough (done 2026-12-12), height from the picture (done 2026-12-12). A wearer who turns round and walks at the drone: done 2026-12-12 (open ground; [[projects/drone/findings/finding-165-a-wearer-who-walks-back-at|finding 165]]). The distance once the feet are out of the picture: being flown ([[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]], [[projects/drone/findings/finding-222-the-camera-looks-too-high-for|finding 222]]). Next: the drone's own approach when the wearer stops ([[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]]). The height that locks up when the barometer sinks ([[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]]). Take-off and detection together ([[projects/drone/problems/S33-take-off-and-detection-do-not-overlap|S33]], the owner 2026-12-16).
2. **The lock after a drop:** done; the evidence floor and the held state were flown and dropped (problems L2 and L3, rounds R017 and `r013b`); drops are rare under the adopted rule. The default lock rule and the walk-in takeover are done (round R011).
3. **The rest of the baseline**: the Pi-speed sets: done (round R020, 3 of 3 with no render running); far fronts [[projects/drone/problems/C11-far-front-views-in-the-follow-called|C11]] (the version 3.5 pilot and the video test judge them). The crop itself: one shared cutting function and 192 px ([[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]]).
4. **The simulator's worlds:** done (problems S2, S3, S4; rounds R015, R019).
5. **The camera's tilt in the yaw loop:** done (problem L8, round R018).
6. **The shade of blue**, a training setting that needs no render: [[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]] ([[projects/drone/problems/D4-the-classifier-may-be-reading-the-exact|D4]]).
7. **Later simulator work:** GPS and height errors are in the loop (problem S8 done, round R022); the follow fails under them (F9, found while iterating, below).
8. **Records:** done (P2 and D7 closed 2026-12-10).
9. **Data version 3.5** (agreed 2026-12-10, every row except row 6; [[projects/drone/plan/data-version-3-5|the plan]]): [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]], with [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]], [[projects/drone/problems/D3-wrong-accepts-are-over-the-2-percent|D3]] and [[projects/drone/problems/C1-head-kept-level-under-motion-capture-poses|C1]], [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]], [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]], [[projects/drone/problems/C5-camera-places-weighted-toward-the-flown-follow|C5]], [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]], [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]], [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]], [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]], [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]], [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]], [[projects/drone/problems/C20-the-test-crops-hold-no-target-with|C20]], [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]].
10. **Video test set 2:** rendered and scored (problems D8, C6 and D10 done; finding 117: with the node's own pipeline the lock holds at 2.5 m, thanks to the torso classifier).

12. **The track regained after a gap:** done (problem L12, round R028).
11. **From the evaluation of 2026-12-11, in this order:**

13. **Flight under GPS error** ([[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]]): the ground-flow velocity proposal, agreed 2026-12-11; tests 1-5 done and passed (findings 119-123); tests 1-6 passed (findings 119-124 and 128): the estimator is in the node and with GPS off the follow flies on it; test 7 measured (40 ms a frame on the Pi, finding 129); the estimator now runs at the camera's rate (finding 130); at the Pi's speed with GPS off every run lasts with `EKF2_EV_DELAY` 60 ms (finding 133), trailing beyond the band about twice as often as with GPS; next the heading swing that loses the wearer at set-off ([[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]], finding 139), then test 8 (the obstacle cue).
14. **The camera as it is mounted** ([[projects/drone/plan/camera-mount-changes|the page and its order]]; asked for by the owner 2026-12-11): the as-built camera flies in the simulator ([[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]], [[projects/drone/findings/finding-143-with-the-camera-as-mounted-the|finding 143]]); the feet are in the picture again since the camera points 22 degrees down (the cut-off feet: closed). Done but for the owner's tilt to one degree.
15. **The follow at the speed the Pi really has:** done (18 of 18 flights; the detector on the camera's chip, item 16, makes it faster still).
16. **The detector on the camera's chip, turned to match the sideways mount** ([[projects/drone/plan/turned-detector|the plan]]; the owner's standard, 2026-12-12; [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]): turned and as good sideways as upright ([[projects/drone/findings/finding-155-turning-the-detectors-filters-gives-a|finding 155]]); the 8-bit version, its speed on the chip, the node's turn of boxes and cut-outs and the drone's settings are done ([[projects/drone/plan/turned-detector|steps 1 to 6]]); left: the live run on the Pi (hardware list, H11). Step 7 needs nobody: the clips, the real footage and Gazebo's pictures go through the real camera's look ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]).

- **A wearer far off in plain view is not taken back after a crossing** ([[projects/drone/problems/L15-a-wearer-standing-far-off-in-plain|L15]], found 2026-12-12): 1 flight of 10.
- **The drone's settings file differs from what was tested** ([[projects/drone/problems/S32-the-drones-settings-file-differs-from-the|S32]], 2026-12-16): corrected; flown on the real Pi (`pi1` to `pi7`). More flights on the Pi wait until the owner connects it again.

17. **Synthetic data improvement plan.** Coverage and paired Blender scenes delivered in [[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify|R031]]. Follow [[projects/drone/plan/synthetic-quality-execution|the plan]] and the D1 bundle decision for the pilot.
18. **[[projects/drone/problems/S26-reproduce-moving-camera-foreground-crossing-on-the|S26]] · [[projects/drone/plan/gazebo-simulation-execution|Gazebo and in-house simulation plan]].** Run the alternate-print fixture with the moving portrait camera and the frozen baseline controller. The recorded moving-camera identity audit passed in [[projects/drone/rounds/R040-audit-recorded-moving-camera-look-alike-identity|R040]].


**The owner, 2026-12-15: the automatic take-off and hover are tested here and then flown, with no hover by hand first. Items 19 to 21 come before the rest.** Items 19, 20, 21 and 24 have a Plan section on their pages.

21. **The one-button take-off on the drone's own model, with the measured faults** ([[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]]): the faults one at a time, the height settings compared, every way out flown, 60 take-offs; ends in a frozen package for the drone (row 14 of the hardware work order). The drone model (S7) and the barometer error (S27) it needs are done.
22. **The camera's measured look in the simulator** ([[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]]): the noise is measured ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]); left: put it in the node's simulated camera and fly the baseline once.

25. **Data version 3.6** ([[projects/drone/plan/data-version-3-6|the nine rows]], approved by the owner 2026-12-15; [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]; **pilot failed its pass mark 2026-12-16**, [[projects/drone/findings/finding-212-version-3-6s-pilot-fails-its-pass|finding 212]]): built in the order of [[projects/drone/plan/data-version-3-6-build|the build page]]; each row's Plan is on its own page: [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]], [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]], [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]], [[projects/drone/problems/C24-the-stills-are-landscape-the-mounted-cameras|C24]], [[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]], [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]], [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]]. The paired stills go to the owner before the pilot. Renders use the other card and lane, so it can run beside items 19 to 21.
26. **Version 3.6 rendered again, one job a still (version 3.6.2)** ([[projects/drone/plan/data-version-process|the process]], the owner 2026-12-16): 2,500 stills, added to version 3.2's; `tools/chain_first.sh render`, then `train`.
27. **Three data candidates from the look at version 3.6's faults** ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]], 2026-12-17): close views from behind ([[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]]), the sizes between ([[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]]), other people's tops ([[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]). Ready as candidates; a version that takes them up needs the owner's yes.
28. **What in version 3.6's plain stills lowers the real-photo score** ([[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]], [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]): four trainings on the stills there are, no render. With it the candidate [[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]].
29. **The training tests** ([[projects/drone/plan/training-tests|the training tests]]; [[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]], [[projects/drone/findings/finding-226-four-data-versions-since-3-2-added|finding 226]]): nine tests of how the shirt model is trained and picked, on the stills there are; written 2026-12-17, run when the owner says go. Item 28 is its test T6.

## Found while iterating

Problems logged while working on something else, not yet weighed against the list above (status `found`; the rule: `wiki/AGENTS.md`, "Issues found while working"). They are evaluated together at the end of a chain, after its training and its simulation rounds, and each then moves to Ready, to a waiting section, into an existing problem, or is dropped with its reason. Never planned from here.

The chain of 2026-12-10 was evaluated on 2026-12-11 (round R024's page). Since then:

- **The camera's mount** ([[projects/drone/plan/camera-mount-changes|what the mount changes]]): the page with the order of work for D11 and the next three.
- **The camera looks a little left of the nose** ([[projects/drone/problems/F14-the-camera-looks-a-little-left-of|F14]], found 2026-12-11).
- **The follow reads the wearer 0.3 m too close** ([[projects/drone/problems/F11-the-follow-reads-the-wearer-0-3-m|F11]], found 2026-12-11): the camera offset is a setting, not adopted; the height's 0.1 m is left.
- **The measured camera look is not in training or in the video tests** ([[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]], found 2026-12-15): a training setting and a second scoring, no render.
- **The Gazebo figure's shirt is half as bright and far more saturated than the real one** ([[projects/drone/problems/S30-the-gazebo-figures-shirt-is-half-as|S30]], found 2026-12-15): [[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]].
- **PX4 drops GPS just after arming and the failsafe lands the simulated take-off** ([[projects/drone/problems/S31-px4-drops-gps-just-after-arming-and|S31]], found 2026-12-15): tried inside S28.
- **Blender crashes at random in a render run** ([[projects/drone/problems/D15-blender-crashes-at-random-in-the-middle|D15]], found 2026-12-15): no stills lost, only time.

## Waiting for the owner's yes

Software, but not to be started: each needs a decision that is the owner's, or, where it says so, an earlier item's result.

- **Data version 3.7** ([[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]]): the table is written (2026-12-17). Its Part B (the render) waits for the owner's yes on the table; its Part A is item 28 above and needs no render.
- **VIO/SLAM: the timing test on the Pi** ([[projects/drone/plan/slam-proposal|the proposal]], step 1; no flying). The owner, 2026-12-11: may need ground speed, VIO/SLAM and GPS, all three ([[projects/drone/plan/position-and-speed-sources|ground speed, VIO/SLAM and GPS together]]). Not started: waits for the owner's go.
- **GPS for the boundary only** ([[projects/drone/plan/gps-fence-only-design|the design]]): waits for the owner's decision, after the follow holds with GPS off.
- **After the building is measured** ([[projects/drone/problems/H8-the-house-is-not-measured-for-the|H8]]): the building in the site world and the remaining scene copies [[projects/drone/problems/S10-three-scenes-have-no-gazebo-copy-and|S10]].
- **The print look-alike at close range** ([[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]): **approved by the owner 2026-12-15** as part of version 3.6; it starts by itself when item 25 has trained models. The fix is in its rows 3 and 5; the test is in Gazebo, once its models are trained (item 25): 15 look-alike crossings, no wrong follow over 1 s.
- **After the follow passes its marks** ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]): wind, a running target, uneven ground [[projects/drone/problems/S12-wind-a-running-target-and-uneven-ground|S12]].
- **A later data version:** [[projects/drone/problems/C23-near-camera-places-are-measured-to-the|C23]] if the version 3.5 pilot's distance report shows too few wearer crops at 2-4 m.

## Waiting for hardware

Software an agent will do, but only after the named hardware item is done. Until then these are not in any plan.

- After the camera is on the bench ([[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]]): camera noise above the renders' range [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]], its detector's speed [[projects/drone/problems/S6-the-cameras-own-detector-speed-is-not|S6]] and [[projects/drone/problems/D6-the-detector-misses-far-and-half-hidden|D6]].
