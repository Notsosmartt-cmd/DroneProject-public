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
3. **The rest of the baseline**: the Pi-speed sets: done (round R020, 3 of 3 with no render running); far fronts and the shirt model's crop at 192 px: in the shirt recognizer's review list under "Waiting for the owner's yes" (2026-12-17).
4. **The simulator's worlds:** done (problems S2, S3, S4; rounds R015, R019).
5. **The camera's tilt in the yaw loop:** done (problem L8, round R018).
6. **The shade of blue:** done 2026-12-17: the classifier does not read the exact shade (D4 closed, answered no); dropping the hue candidate C14 is in the review list below.
7. **Later simulator work:** GPS and height errors are in the loop (problem S8 done, round R022); the follow fails under them (F9, found while iterating, below).
8. **Records:** done (P2 and D7 closed 2026-12-10).
9. **The six real follows as simulated flights and an exam for both simulators** ([[projects/drone/problems/S46-rebuild-the-six-real-follows-as-simulated|S46]], the owner's ask of 2026-12-21; handed to the simulation session).
9. **Data version 3.5:** its pilot failed 2026-12-10. Its candidates got verdicts 2026-12-17 (C1, C3, C13, C20 done; C2, C5 dropped); the others are in the review list below.
10. **Video test set 2:** rendered and scored (problems D8, C6 and D10 done; finding 117: with the node's own pipeline the lock holds at 2.5 m, thanks to the torso classifier).

12. **The track regained after a gap:** done (problem L12, round R028).
11. **From the evaluation of 2026-12-11, in this order:**

13. **Flight under GPS error** ([[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]]): the ground-flow velocity proposal, agreed 2026-12-11; tests 1-5 done and passed (findings 119-123); tests 1-6 passed (findings 119-124 and 128): the estimator is in the node and with GPS off the follow flies on it; test 7 measured (40 ms a frame on the Pi, finding 129); the estimator now runs at the camera's rate (finding 130); at the Pi's speed with GPS off every run lasts with `EKF2_EV_DELAY` 60 ms (finding 133), trailing beyond the band about twice as often as with GPS; next the heading swing that loses the wearer at set-off ([[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]], finding 139), then test 8 (the obstacle cue).
14. **The camera as it is mounted:** done 2026-12-18 ([[projects/drone/plan/camera-mount-changes|the page and its order]]): the as-built camera flies in every simulated follow, and its turn to the left costs nothing up to 10 degrees. The tilt to one degree is on the hardware list.
15. **The follow at the speed the Pi really has:** done (18 of 18 flights; the detector on the camera's chip, item 16, makes it faster still).
16. **The detector on the camera's chip, turned to match the sideways mount** ([[projects/drone/plan/turned-detector|the plan]]; the owner's standard, 2026-12-12; [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]): turned and as good sideways as upright ([[projects/drone/findings/finding-155-turning-the-detectors-filters-gives-a|finding 155]]); the 8-bit version, its speed on the chip, the node's turn of boxes and cut-outs and the drone's settings are done ([[projects/drone/plan/turned-detector|steps 1 to 6]]); left: the live run on the Pi (hardware list, H11). Step 7 needs nobody: the clips, the real footage and Gazebo's pictures go through the real camera's look ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]).

- **A wearer far off in plain view is not taken back after a crossing** ([[projects/drone/problems/L15-a-wearer-standing-far-off-in-plain|L15]], found 2026-12-12): 1 flight of 10.
- **The drone's settings file differs from what was tested** ([[projects/drone/problems/S32-the-drones-settings-file-differs-from-the|S32]], 2026-12-16): corrected; flown on the real Pi (`pi1` to `pi7`). More flights on the Pi wait until the owner connects it again.

17. **Synthetic data improvement plan.** Coverage and paired Blender scenes delivered in [[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify|R031]]. Follow [[projects/drone/plan/synthetic-quality-execution|the plan]] and the D1 bundle decision for the pilot.


**The owner, 2026-12-15: the automatic take-off and hover are tested here and then flown, with no hover by hand first. Items 19 to 21 come before the rest.** Items 19, 20, 21 and 24 have a Plan section on their pages.

21. **The one-button take-off on the drone's own model, with the measured faults** ([[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]]): the faults one at a time, the height settings compared, every way out flown, 60 take-offs; ends in a frozen package for the drone (row 14 of the hardware work order). The drone model (S7) and the barometer error (S27) it needs are done.

25. **Data version 3.6:** pilot failed 2026-12-16 ([[projects/drone/findings/finding-212-version-3-6s-pilot-fails-its-pass|finding 212]]); rendered again as 3.6.2 and scored ([[projects/drone/findings/finding-220-version-3-6-passes-its-marks-on|finding 220]]): the base for the next version, not on the drone. Its candidates got verdicts 2026-12-17 (C24 done, C2 dropped); the others are in the review list below.
26. **Version 3.6 rendered again, one job a still (version 3.6.2):** done 2026-12-16.
27. **Three data candidates from the look at version 3.6's faults** (C26, C27, C28; [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]): written 2026-12-17; in the review list below.
28. **What in version 3.6's plain stills lowers the real-photo score:** answered 2026-12-17 ([[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]): real strangers score as the wearer; the back stills win back 5 points. D16 waits for the owner's word on the averaged model.
29. **The training tests** ([[projects/drone/plan/training-tests|the training tests]]): done 2026-12-17, findings 230 to 235: today's training settings stay; the cloth step, the averaged model and the model to fly are in the review list below.

- **Several simulated flights at once** ([[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]): built and in use, four to five at once; left to measure is training on the graphics card beside them.
- **Half hidden behind a wall the wearer is let go of after 20 s** ([[projects/drone/problems/L19-half-hidden-behind-a-wall-the-wearer|L19]]): the rules are built and passed the walls (`low28`, `low29`, 8 of 8 each); left is what they cost with strangers on the real clips.

## Found while iterating

Problems logged while working on something else, not yet weighed against the list above (status `found`; the rule: `wiki/AGENTS.md`, "Issues found while working"). They are evaluated together at the end of a chain, after its training and its simulation rounds, and each then moves to Ready, to a waiting section, into an existing problem, or is dropped with its reason. Never planned from here.

The chain of 2026-12-10 was evaluated on 2026-12-11 (round R024's page). Since then:

- **The six real follows compiled** ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]): [[projects/drone/problems/S41-the-simulated-walks-never-go-faster-than|S41]] (walks too slow), [[projects/drone/problems/S42-the-simulated-second-person-stands-still-4|S42]] (second person stands still), [[projects/drone/problems/S43-neither-simulator-slows-the-picture-rate-with|S43]] (no slowdown with people), [[projects/drone/problems/S44-the-fast-simulator-knows-the-shirt-check|S44]] (fast simulator's shirt answers from old clips).
- **Flight 1's setup in the fast simulator** (R044, 2026-12-21): [[projects/drone/problems/problems/S45-the-fast-simulator-does-not-reproduce-flight|S45]] (3.2 m and 1.40 m against flight 1's true 4.44 m and 1.85 m).
- **Flights 44 and 45** ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]]): [[projects/drone/problems/L21-with-a-second-person-close-by-the|L21]] (a second person drops the wearer), [[projects/drone/problems/L22-the-shirt-check-costs-about-40-ms|L22]] (the shirt check slows the picture rate with more people), [[projects/drone/problems/L23-facing-into-a-low-sun-the-wearer|L23]] (backlit wearer).
- **The camera's mount** ([[projects/drone/plan/camera-mount-changes|what the mount changes]]): the page with the order of work for D11 and the next three.
- **The Gazebo figure's shirt is half as bright and far more saturated than the real one** ([[projects/drone/problems/S30-the-gazebo-figures-shirt-is-half-as|S30]], found 2026-12-15): [[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]].
- **In turning walks the drone passes less than a metre over the wearer's head** ([[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]], found in round R043): turns up to 90 degrees are safe ([[projects/drone/findings/finding-265-the-follow-carries-a-turn-of|finding 265]]), turning right round is not.
- **At a brisk walk the drone stays half a metre too far behind** ([[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]], found in round R043).
- **Real back views of the wearer are refused one time in four and the follow lets go** ([[projects/drone/problems/L20-real-back-views-of-the-wearer-are|L20]], found in round R044): the largest open question of the straight follow.
- **Seen at an angle behind a wall the shoulders read too far** ([[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]], found 2026-12-19): stands before the side step that prevents close passes (F22).
- **The program takes the camera to look 12 degrees further down than it does** ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]], found in the first real follow, 2026-12-20): flew too low, with the propellers at head height at times, and too far back. First to do, as one change with the next two; the owner asked to wait.
- **The turned detector on the chip puts every box too high** ([[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]], found 2026-12-20).
- **The drone gives up looking after 6 seconds, the simulator looks for 30** ([[projects/drone/problems/F28-the-drone-gives-up-looking-after-6|F28]], found 2026-12-20 in the second real follow): two settings never reached the drone; the owner's yes is needed.
- **The height correction stops at 2 m** ([[projects/drone/problems/F25-the-height-correction-stops-at-2-m|F25]], found 2026-12-20): not before F27.
- **The battery warnings come far too early** ([[projects/drone/problems/H19-the-battery-warnings-come-far-too-early|H19]], found 2026-12-20): one Pixhawk setting, worked out on 14 flights; waits for the owner's yes.
- **After a landing the program engages on the ground** ([[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]], found 2026-12-20): harmless with the motors off.
- [[projects/drone/problems/P10-the-field-cards-up-and-down-are|P10]]: The field card's up and down are the opposite of the owner's; a missing video sounds like a saved one (found in the bench tests, 2026-12-19)
- [[projects/drone/problems/H15-a-bump-of-the-throttle-while-reaching|H15]]: a bump of the throttle while reaching for Land can take over from the autopilot (found in the bench tests, 2026-12-19)
- [[projects/drone/problems/S37-the-simulated-drone-stands-on-a-20|S37]]: the simulated drone stands on a 20 cm square, the real one on its narrow body, so the simulator never shows it tipping at the take-off (found 2026-12-19)

## Waiting for the owner's yes

Software, but not to be started: each needs a decision that is the owner's, or, where it says so, an earlier item's result.

- **A later data version:** trees [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]], snow [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]] (both counted again on version 3.7, [[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]). The look-alike with another print [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]] waits for its Gazebo test, [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]] below.
- **VIO/SLAM: the timing test on the Pi** ([[projects/drone/plan/slam-proposal|the proposal]], step 1; no flying). The owner, 2026-12-11: may need ground speed, VIO/SLAM and GPS, all three ([[projects/drone/plan/position-and-speed-sources|ground speed, VIO/SLAM and GPS together]]). Not started: waits for the owner's go.
- **GPS for the boundary only** ([[projects/drone/plan/gps-fence-only-design|the design]]): waits for the owner's decision, after the follow holds with GPS off.
- **After the building is measured** ([[projects/drone/problems/H8-the-house-is-not-measured-for-the|H8]]): the building in the site world and the remaining scene copies [[projects/drone/problems/S10-three-scenes-have-no-gazebo-copy-and|S10]].
- **After the follow passes its marks** ([[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]): wind, a running target, uneven ground [[projects/drone/problems/S12-wind-a-running-target-and-uneven-ground|S12]].
- **A later data version:** [[projects/drone/problems/C23-near-camera-places-are-measured-to-the|C23]] if the version 3.5 pilot's distance report shows too few wearer crops at 2-4 m.
- **The next data version** ([[projects/drone/plan/data-version-next|what it would carry]]; [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]): its base is version 3.7 (the owner, 2026-12-19); to decide: when to start, and which of the proposed changes. In it: [[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]], [[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]; to look at with it: [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]], and the look-alike [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]] (no priority, the owner, 2026-12-19). Blender's crashes while rendering ([[projects/drone/problems/D15-blender-crashes-at-random-in-the-middle|D15]]) wait with S9.

## Waiting for hardware

Software an agent will do, but only after the named hardware item is done. Until then these are not in any plan.

- After the camera is on the bench ([[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]]): camera noise above the renders' range [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]], its detector's speed [[projects/drone/problems/S6-the-cameras-own-detector-speed-is-not|S6]] and [[projects/drone/problems/D6-the-detector-misses-far-and-half-hidden|D6]].
