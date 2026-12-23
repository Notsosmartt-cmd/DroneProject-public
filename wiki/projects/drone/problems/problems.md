---
generated_by: tools/wiki_nodes.py index
title: >-
  Problems: every open problem and data candidate, by id
category: projects
tags: [drone, index]
node: index
id: problems
sources:
  - "local: tools/wiki_nodes.py"
created: 2026-12-09T23:00:00Z
updated: 2026-12-23T16:31:00Z
summary: >-
  Index of the problem pages: one page per problem with its evidence, fix, test and status. Rebuilt by tools/wiki_nodes.py index; do not edit by hand.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-23
---

# Problems

One page per problem. Open one by id: `python -I tools/wiki_nodes.py path F2`. Add one: `new problem`. This page is rebuilt by `tools/wiki_nodes.py index`; edit the problem pages, not this one. Back to the [[projects/drone/drone-project-overview|project hub]]; the order of work is [[projects/drone/plan/work-order|the work order]].

**Now:** 95 done, 15 dropped, 22 found, 13 in-progress, 11 open, 16 waiting (172 pages).

**Who can close them:** 14 software and ready for an agent, 36 software but waiting (for the owner's yes or for hardware), 12 hardware (the owner's hands). The two lists: [[projects/drone/plan/work-order-software|software work order]], [[projects/drone/plan/work-order-hardware|hardware work order]].

## The lock and the identity check (the node)

| Id | Problem | Status | Who | Waits for | Tested in |
|---|---|---|---|---|---|
| [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]] | The lock drains on the target's plain back | done | software |  | replay, then Gazebo |
| [[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]] | After a drop the evidence keeps sinking | dropped | software |  | replay |
| [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]] | The node stops 3 s after a drop while the tracker still has the person | dropped | software |  | Gazebo |
| [[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]] | No lock at the start when the person's back is turned | done | software |  | Gazebo |
| [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]] | A person crossing in the classifier's crop drops the lock | done | software |  | replay, then Gazebo |
| [[projects/drone/problems/L6-from-straight-behind-the-classifier-cannot-confirm|L6]] | From straight behind the classifier cannot confirm the target | dropped | software |  | Gazebo |
| [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]] | Which lock rule is the default | done | software |  | Gazebo |
| [[projects/drone/problems/L8-the-yaw-loop-and-the-trackers-shift|L8]] | The yaw loop and the tracker's shift assume a level lens | done | software |  | replay, then Gazebo |
| [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] | The tracker swaps two people's track numbers at a close crossing | done | software |  | replay, then Gazebo |
| [[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]] | A person crossing in front breaks the target's track, and the lock does not pass to the new track | done | software |  | Gazebo |
| [[projects/drone/problems/L11-the-second-pi-speed-follow-run-stops|L11]] | The second Pi-speed follow run stops in its first 20 s | done | software |  |  |
| [[projects/drone/problems/L12-a-hover-run-can-lose-the-wearer|L12]] | A hover run can lose the wearer in its first 3 s | done | software |  |  |
| [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]] | A walk-in takeover during the print look-alike crossing followed the look-alike | waiting | software | D1 |  |
| [[projects/drone/problems/L14-in-the-textured-follow-world-the-lock|L14]] | In the textured follow world the lock took 63 s longer to come | dropped | software |  |  |
| [[projects/drone/problems/L15-a-wearer-standing-far-off-in-plain|L15]] | A wearer standing far off in plain view is not taken back after a crossing | in-progress | software |  |  |
| [[projects/drone/problems/L16-the-lock-chain-has-not-been-run|L16]] | The lock chain has not been run on the real clips | done | software |  |  |
| [[projects/drone/problems/L17-the-lock-flips-many-times-a-second|L17]] | The lock flips many times a second between two tracks of the same person | done | software |  |  |
| [[projects/drone/problems/L18-a-wearer-standing-with-their-back-to|L18]] | A wearer standing with their back to the drone at the take-off is never locked | done | software |  |  |
| [[projects/drone/problems/L19-half-hidden-behind-a-wall-the-wearer|L19]] | Half hidden behind a wall the wearer is let go of after 20 seconds in plain view | in-progress | software |  |  |
| [[projects/drone/problems/L20-real-back-views-of-the-wearer-are|L20]] | Real back views of the wearer are refused one time in four and the follow lets go | found | software |  |  |
| [[projects/drone/problems/L21-with-a-second-person-close-by-the|L21]] | With a second person close by the drone drops the wearer for a moment about ten times a minute | found | software |  |  |
| [[projects/drone/problems/L22-the-shirt-check-costs-about-40-ms|L22]] | The shirt check costs about 40 ms a person, so with two or three people in view the picture rate falls from 14 to about 10.5 a second | found | software |  |  |
| [[projects/drone/problems/L23-facing-into-a-low-sun-the-wearer|L23]] | Facing into a low sun the wearer is a dark outline and the shirt check turns them down | found | software |  |  |

## The follow at the goal distance

| Id | Problem | Status | Who | Waits for | Tested in |
|---|---|---|---|---|---|
| [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]] | The follow's limits were set for 9 m | in-progress | software |  | Gazebo |
| [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]] | Nothing protects the gap when the person stops | done | software |  | Gazebo |
| [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]] | The drone turns too slowly for a person walking across close in | done | software |  | Gazebo |
| [[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]] | At 2 m up the height rests on the barometer and GPS | done | software |  | Gazebo |
| [[projects/drone/problems/F5-the-range-check-assumed-a-level-lens|F5]] | The range check assumed a level lens | done | software |  | replay, Gazebo |
| [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]] | The camera's lens, its tilt and the wearer's height are not measured | waiting | hardware | H5 | bench or field |
| [[projects/drone/problems/F7-bare-props-close-to-the-wearer|F7]] | Bare props close to the wearer | open | hardware | H2 | bench or field, a written rule |
| [[projects/drone/problems/F8-the-follow-engages-on-a-person-35|F8]] | The follow engages on a person 35 m away and loses them | done | software |  | Gazebo |
| [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]] | The follow fails under GPS error | in-progress | software |  |  |
| [[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]] | The node cannot read a camera rolled 90 degrees | done | software |  |  |
| [[projects/drone/problems/F11-the-follow-reads-the-wearer-0-3-m|F11]] | The follow reads the wearer 0.3 m too close | done | software |  |  |
| [[projects/drone/problems/F12-the-heading-drifts-with-gps-off|F12]] | The heading drifts with GPS off | in-progress | software |  |  |
| [[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]] | The level camera cuts off the feet at the follow distance | done | software |  |  |
| [[projects/drone/problems/F14-the-camera-looks-a-little-left-of|F14]] | The camera looks a little left of the nose | done | software |  |  |
| [[projects/drone/problems/F15-the-drone-hovers-when-the-wearer-walks|F15]] | The drone hovers when the wearer walks past it | done | software |  |  |
| [[projects/drone/problems/F16-the-node-sometimes-crashes-as-it-closes|F16]] | The node sometimes crashes as it closes | done | software |  |  |
| [[projects/drone/problems/F17-the-drone-passes-over-a-wearer-who|F17]] | The drone passes over a wearer who turns round and walks back at it | done | software |  |  |
| [[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]] | In the hover the camera looks 12 degrees down, not the 22 measured on the bench | in-progress | software |  |  |
| [[projects/drone/problems/F19-in-wind-the-hand-over-once-lost|F19]] | In wind the hand-over once lost the wearer and climbed away by mistake | done | software |  |  |
| [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]] | The drone comes on too fast when the wearer stops, and climbs away | in-progress | software |  |  |
| [[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]] | The height from the picture locks up when the barometer sinks during the search | in-progress | software |  |  |
| [[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]] | In turning walks the drone passes less than a metre over the wearer's head | found | software |  |  |
| [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]] | At a brisk walk the drone stays half a metre too far behind | found | software |  |  |
| [[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]] | Seen at an angle behind a wall the shoulders read too far and the drone comes onto the wearer | found | software |  |  |
| [[projects/drone/problems/F25-the-height-correction-stops-at-2-m|F25]] | The height correction stops at 2 m and the real barometer went further | found | software |  |  |
| [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]] | After an automatic landing the program starts to follow again on the ground | found | software |  |  |
| [[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]] | The program takes the camera to look 12 degrees further down than it does | found | software |  |  |
| [[projects/drone/problems/F28-the-drone-gives-up-looking-after-6|F28]] | The drone gives up looking after 6 seconds, the simulator looks for 30 | found | software |  |  |

## The simulator

| Id | Problem | Status | Who | Waits for | Tested in |
|---|---|---|---|---|---|
| [[projects/drone/problems/S1-camera-heights-and-follow-distance-were-set|S1]] | Camera, heights and follow distance were set in ten places that disagreed | done | software |  | a written rule, Gazebo |
| [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]] | The classifier reads the Gazebo figure differently from the renders | done | software |  | Gazebo |
| [[projects/drone/problems/S3-the-classifier-sets-fly-in-plain-shape|S3]] | The classifier sets fly in plain-shape worlds | done | software |  | Gazebo |
| [[projects/drone/problems/S4-the-figures-turn-on-the-spot|S4]] | The figures turn on the spot | done | software |  | Gazebo |
| [[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]] | The camera's noise is not measured | done | software |  | bench or field, then Gazebo |
| [[projects/drone/problems/S6-the-cameras-own-detector-speed-is-not|S6]] | The camera's own detector speed is not measured | waiting | software | H5 | bench or field, then Gazebo |
| [[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]] | The QAV250 model is built from estimates | done | software |  | bench or field, then Gazebo |
| [[projects/drone/problems/S8-gps-and-height-errors-are-not-in|S8]] | GPS and height errors are not in the loop | done | software |  | Gazebo |
| [[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]] | Programs crash on this PC under load | open | hardware |  | bench or field |
| [[projects/drone/problems/S10-three-scenes-have-no-gazebo-copy-and|S10]] | Three scenes have no Gazebo copy and the building is a placeholder | waiting | software | H8, and a checkpoint that needs another scene copy | Gazebo, bench or field |
| [[projects/drone/problems/S11-results-did-not-say-which-simulator-they|S11]] | Results did not say which simulator they came from | done | software |  | a written rule |
| [[projects/drone/problems/S12-wind-a-running-target-and-uneven-ground|S12]] | Wind, a running target and uneven ground are not flown | waiting | software | F1 | Gazebo |
| [[projects/drone/problems/S13-the-torso-crop-reads-the-gazebo-figures|S13]] | The torso crop reads the Gazebo figure's back as not target twice as often | dropped | software |  |  |
| [[projects/drone/problems/S14-gazebo-has-no-print-look-alike-and|S14]] | Gazebo has no print look-alike and an ideal camera | done | software |  |  |
| [[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]] | The simulated camera is not the one on the drone | done | software |  |  |
| [[projects/drone/problems/S16-one-button-test-reports-hover-before-reaching|S16]] | One button test reports hover before reaching height | done | software |  |  |
| [[projects/drone/problems/S17-reproduce-gazebo-results-and-build-offline-simulation|S17]] | Reproduce Gazebo results and build offline simulation scoring fixtures | done | software |  |  |
| [[projects/drone/problems/S18-give-gazebo-runs-versioned-scenarios-and-isolated|S18]] | Give Gazebo runs versioned scenarios and isolated output directories | done | software |  |  |
| [[projects/drone/problems/S19-establish-matched-gazebo-baselines-with-camera-aware|S19]] | Establish matched Gazebo baselines with camera-aware scoring | done | software |  |  |
| [[projects/drone/problems/S20-compare-landscape-and-as-built-camera-profiles|S20]] | Compare landscape and as-built camera profiles on matched courses | done | software |  |  |
| [[projects/drone/problems/S21-verify-matched-clear-and-occluded-gazebo-visibility|S21]] | Verify matched clear and occluded Gazebo visibility fixtures | done | software |  |  |
| [[projects/drone/problems/S22-verify-animated-actor-pixels-at-occlusion-boundaries|S22]] | Verify animated actor pixels at occlusion boundaries | done | software |  |  |
| [[projects/drone/problems/S23-verify-tree-cover-against-the-animated-actor|S23]] | Verify tree cover against the animated actor mask | done | software |  |  |
| [[projects/drone/problems/S24-verify-foreground-actor-overlap-with-distinct-gazebo|S24]] | Verify foreground actor overlap with distinct Gazebo labels | done | software |  |  |
| [[projects/drone/problems/S25-reproduce-moving-camera-identity-events-with-ambiguity|S25]] | Reproduce moving-camera identity events with ambiguity and gap accounting | done | software |  |  |
| [[projects/drone/problems/S26-reproduce-moving-camera-foreground-crossing-on-the|S26]] | Reproduce moving-camera foreground crossing on the current portrait baseline | done | software |  |  |
| [[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]] | The simulated barometer has none of the thrust and ground error measured on the drone | done | software |  |  |
| [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]] | The one-button take-off has only flown on the stock drone with ideal sensors | in-progress | software |  |  |
| [[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]] | The radio's take-off logic exists only as a table | done | software |  |  |
| [[projects/drone/problems/S30-the-gazebo-figures-shirt-is-half-as|S30]] | The Gazebo figure's shirt is half as bright and far more saturated than the real one | found | software |  |  |
| [[projects/drone/problems/S31-px4-drops-gps-just-after-arming-and|S31]] | PX4 drops GPS just after arming and the failsafe lands the simulated take-off | done | software |  |  |
| [[projects/drone/problems/S32-the-drones-settings-file-differs-from-the|S32]] | The drone's settings file differs from the settings the take-offs and hand-overs were tested with | in-progress | software |  |  |
| [[projects/drone/problems/S33-take-off-and-detection-do-not-overlap|S33]] | Take-off and detection do not overlap: Follow waits 20 s, and the Pi's program does not start by itself | in-progress | software |  |  |
| [[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]] | Only one simulated flight runs at a time on a PC that has room for more | in-progress | software |  |  |
| [[projects/drone/problems/S35-only-one-simulated-flight-could-fly-at|S35]] | Only one simulated flight could fly at a time | dropped | software |  |  |
| [[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]] | Every idea waits for flights in real time: no fast simulator of the follow logic | done | software |  |  |
| [[projects/drone/problems/S37-the-simulated-drone-stands-on-a-20|S37]] | The simulated drone stands on a 20 cm square, the real one on its narrow body, so it never tips at take-off | found | software |  |  |
| [[projects/drone/problems/S41-the-simulated-walks-never-go-faster-than|S41]] | The simulated walks never go faster than 1.4 m/s, the real wearer walks up to about 2 m/s | found | software |  |  |
| [[projects/drone/problems/S42-the-simulated-second-person-stands-still-4|S42]] | The simulated second person stands still 4 to 10 m away; the real one walked beside the wearer | found | software |  |  |
| [[projects/drone/problems/S43-neither-simulator-slows-the-picture-rate-with|S43]] | Neither simulator slows the picture rate with more people in view as the Pi does | found | software |  |  |
| [[projects/drone/problems/S44-the-fast-simulator-knows-the-shirt-check|S44]] | The fast simulator knows the shirt check only from the old clips, not from the six real follows | found | software |  |  |
| [[projects/drone/problems/S45-the-fast-simulator-does-not-reproduce-flight|S45]] | The fast simulator does not reproduce flight 1: 3.2 m back and 1.40 m up where flight 1 was truly 4.44 m and 1.85 m | found | software |  |  |
| [[projects/drone/problems/S46-rebuild-the-six-real-follows-as-simulated|S46]] | Rebuild the six real follows as simulated flights, and make both simulators pass them as an exam | open | software |  |  |

## Data and models

| Id | Problem | Status | Who | Waits for | Tested in |
|---|---|---|---|---|---|
| [[projects/drone/problems/C24-the-stills-are-landscape-the-mounted-cameras|C24]] | The stills are landscape; the mounted camera's picture, turned upright, is portrait | done | software |  |  |
| [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]] | The next data version (3.5) is not agreed | waiting | software | the owner's yes | a data version |
| [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]] | Too few training targets and thresholds picked on too few | done | software |  | a data version |
| [[projects/drone/problems/D3-wrong-accepts-are-over-the-2-percent|D3]] | Wrong accepts are over the 2 percent limit | done | software |  | a data version |
| [[projects/drone/problems/D4-the-classifier-may-be-reading-the-exact|D4]] | The classifier may be reading the exact shade of blue | done | software |  | replay |
| [[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]] | The node cuts crops differently from training | done | software | H11 | replay |
| [[projects/drone/problems/D6-the-detector-misses-far-and-half-hidden|D6]] | The detector misses far and half-hidden people | waiting | software | H5 | a data version, bench or field |
| [[projects/drone/problems/D7-version-3-4s-folder-holds-stills-of-a|D7]] | Version 3.4's folder holds stills of a generator on hold | done | software |  | a written rule |
| [[projects/drone/problems/D8-the-goal-follow-clips-find-no-camera|D8]] | The goal-follow clips find no camera place in Desert Highway | done | software |  |  |
| [[projects/drone/problems/D9-version-3-5s-changes-were-never-tested-one|D9]] | Version 3.5's changes were never tested one at a time | done | software |  |  |
| [[projects/drone/problems/D10-the-video-test-scores-with-an-older|D10]] | The video test scores with an older lock rule and no torso classifier | done | software |  |  |
| [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]] | The camera's own detector sees people sideways | in-progress | software |  |  |
| [[projects/drone/problems/D12-compare-real-and-synthetic-coverage-before-the|D12]] | Compare real and synthetic coverage before the next render pilot | done | software |  |  |
| [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]] | The measured camera look is not in training or in the video tests | done | software |  |  |
| [[projects/drone/problems/D14-the-scoreboard-has-no-real-crops-labelled|D14]] | The scoreboard has no real crops labelled by what they show | done | software |  |  |
| [[projects/drone/problems/D15-blender-crashes-at-random-in-the-middle|D15]] | Blender crashes at random in the middle of a render run | waiting | software | S9 |  |
| [[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]] | What in version 3.6's plain stills lowers the real-photo score is not isolated | done | software |  |  |
| [[projects/drone/problems/D17-the-training-batch-size-was-never-tested|D17]] | The training batch size was never tested | done | software |  |  |
| [[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]] | The torso model still knows only version 3.2 and overrules a newer shirt model | done | software |  |  |
| [[projects/drone/problems/D19-single-training-runs-differ-by-up-to|D19]] | Single training runs differ by up to 22 points on the real photos | done | software |  |  |
| [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]] | The turned detector on the chip puts every box too high | found | software |  |  |

## Data candidates (fixed in the stills)

| Id | Problem | Status | Who | Waits for | Tested in |
|---|---|---|---|---|---|
| [[projects/drone/problems/C1-head-kept-level-under-motion-capture-poses|C1]] | Head kept level under motion-capture poses | done | software |  | a data version |
| [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]] | Back views need 80 px of readable print for a firm label | dropped | software |  | a data version |
| [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]] | A validation batch from runs of its own with every pilot and full batch | done | software |  | a data version |
| [[projects/drone/problems/C4-a-floor-on-the-persons-size-before|C4]] | A floor on the person's size before a crop gets a firm label | dropped | software |  | a data version |
| [[projects/drone/problems/C5-camera-places-weighted-toward-the-flown-follow|C5]] | Camera places weighted toward the flown follow geometry | dropped | software |  | a data version |
| [[projects/drone/problems/C6-a-second-video-test-set-with-the|C6]] | A second video test set with the corrected shirt and heads | done | software |  | a data version |
| [[projects/drone/problems/C7-frames-along-flown-paths-from-a-blender|C7]] | Frames along flown paths from a Blender playback | dropped | software |  | a data version |
| [[projects/drone/problems/C8-viewpoints-from-a-confirm-manoeuvre-to-the|C8]] | Viewpoints from a confirm manoeuvre to the side or front | dropped | software |  | a data version |
| [[projects/drone/problems/C9-closed-loop-the-targets-plain-back-is|C9]] | Closed loop: the target's plain back is called not target | done | software |  | a data version |
| [[projects/drone/problems/C10-a-person-crossing-in-front-of-the|C10]] | A person crossing in front of the target in the crop | done | software |  | a data version |
| [[projects/drone/problems/C11-far-front-views-in-the-follow-called|C11]] | Far front views in the follow called not target | done | software | D1 | a data version |
| [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]] | Camera noise above the renders' range | waiting | software | H5 | a data version |
| [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]] | Near views for the follow goal | done | software |  | a data version |
| [[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]] | More variation in the shade of blue in training | dropped | software |  | a training recipe |
| [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]] | The same cloth without the print is accepted too often | done | software | D1 | a data version |
| [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]] | Targets in direct sun are called not target twice as often | done | software | D1 | a data version |
| [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]] | Targets among trees are called not target more often | waiting | software | D1 | a data version |
| [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]] | In snow other people are accepted as the target more often | waiting | software | D1 | a data version |
| [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]] | People cut by the frame or half hidden are rare in the stills | waiting | software | D1 | a data version |
| [[projects/drone/problems/C20-the-test-crops-hold-no-target-with|C20]] | Targets crouching, sitting, kneeling or bending are missed twice as often, and the test holds only 18 of them | done | software |  | a data version |
| [[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]] | The classifier throws away the close view: a look at the torso at full size | done | software |  | a training recipe |
| [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]] | A blue long-sleeve with another print is the look-alike accepted most often | waiting | software | L13 | a data version |
| [[projects/drone/problems/C23-near-camera-places-are-measured-to-the|C23]] | Near camera places are measured to the group, so the wearer ends up farther than drawn | waiting | software | the version 3.5 pilot's distance report | a data version |
| [[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]] | The rendered shirt is a third darker and flatter than in the real crops | done | software |  |  |
| [[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]] | No close views of the wearer from behind, the follow's own view | done | software |  |  |
| [[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]] | Wearer crops between 200 and 550 px are thin, where half the real ones are | dropped | software |  |  |
| [[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]] | Other people in the stills wear blue far more often and dark far less often than real people | waiting | software | D1 |  |
| [[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]] | The plain stills never show the wearer from behind, and call look-alikes from behind not target three times as often | done | software |  |  |
| [[projects/drone/problems/C31-a-strangers-box-that-holds-a-piece|C31]] | A stranger's box that holds a piece of the wearer is taken for the wearer | dropped | software |  |  |

## The bench and the first flights

| Id | Problem | Status | Who | Waits for | Tested in |
|---|---|---|---|---|---|
| [[projects/drone/problems/H1-the-four-props-are-all-one-direction|H1]] | The four props are all one direction | done | hardware |  | bench or field |
| [[projects/drone/problems/H2-esc-rating-weights-and-hover-time-are|H2]] | ESC rating, weights and hover time are not known | open | hardware |  | bench or field |
| [[projects/drone/problems/H3-no-serial-lead-from-the-pi-to|H3]] | No serial lead from the Pi to the Pixhawk | open | hardware |  | bench or field |
| [[projects/drone/problems/H4-failsafe-and-range-checks-are-owed|H4]] | Failsafe and range checks are owed | open | hardware |  | bench or field |
| [[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]] | The camera is not here and its mounts are not made | open | hardware |  | bench or field |
| [[projects/drone/problems/H7-hand-flying-practice-is-far-short-of|H7]] | Hand-flying practice is far short of its aim | open | hardware |  | bench or field |
| [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]] | The autopilot's height settings are not set from a hover log | open | hardware | H2 | bench or field |
| [[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]] | First manual flight tipped and did not sustain hover | dropped | hardware |  |  |
| [[projects/drone/problems/H11-tests-still-owed-on-the-physical-pi|H11]] | Tests still owed on the physical Pi | open | hardware |  |  |
| [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]] | The take-off settings and the radio's logic are not on the drone | open | hardware | S28 |  |
| [[projects/drone/problems/H13-the-pi-has-not-run-on-flight|H13]] | The Pi has not run on flight power through lead A | done | hardware | the owner's yes | bench, props off |
| [[projects/drone/problems/H15-a-bump-of-the-throttle-while-reaching|H15]] | A bump of the throttle while reaching for Land can take over from the autopilot | found | software |  |  |
| [[projects/drone/problems/H16-the-press-met-a-moment-without-gps|H16]] | The press met a moment without GPS, so the automatic take-off was refused | done | hardware |  |  |
| [[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]] | The first automatic take-off tipped onto its front left corner and spun on the ground | done | hardware |  |  |
| [[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]] | The rear left propeller slipped on its motor | done | hardware |  |  |
| [[projects/drone/problems/H19-the-battery-warnings-come-far-too-early|H19]] | The battery warnings come far too early because the sag under load is not allowed for | found | hardware |  |  |

## Records and process

| Id | Problem | Status | Who | Waits for | Tested in |
|---|---|---|---|---|---|
| [[projects/drone/problems/P1-fixes-outside-the-stills-had-no-list|P1]] | Fixes outside the stills had no list | done | software |  | a written rule |
| [[projects/drone/problems/P2-audit-findings-75-to-78-carry-times|P2]] | Audit findings 75 to 78 carry times later than their files | done | software |  | a written rule |
| [[projects/drone/problems/P3-two-sessions-used-the-simulator-at-once|P3]] | Two sessions used the simulator at once | done | software |  | a written rule |
| [[projects/drone/problems/P4-the-working-tree-holds-days-of-uncommitted|P4]] | The working tree holds days of uncommitted work | done | software |  | a written rule |
| [[projects/drone/problems/P5-the-render-and-training-chain-fails-on|P5]] | The render and training chain fails on its own scripts | done | software |  |  |
| [[projects/drone/problems/P6-the-adopted-vision-stack-is-only-in|P6]] | The adopted vision stack is only in the test scripts, not the node's config files | done | software |  |  |
| [[projects/drone/problems/P8-scoring-held-the-graphics-cards-lane-and|P8]] | Scoring held the graphics card's lane and opened every picture again for every run | done | software |  |  |
| [[projects/drone/problems/P9-jobs-of-two-agents-waited-for-each|P9]] | Jobs of two agents waited for each other on a PC that had room | done | software |  |  |
| [[projects/drone/problems/P10-the-field-cards-up-and-down-are|P10]] | The field card's up and down are the opposite of the owner's, and a missing video sounds like a saved one | found | software |  |  |
| [[projects/drone/problems/P11-the-flight-video-shows-words-where-numbers|P11]] | The flight video shows words where numbers would help | done | software |  |  |
| [[projects/drone/problems/P12-the-flight-logs-hold-nothing-of-the|P12]] | The flight logs hold nothing of the Pi's own load, heat and power, nor the camera chip's timing | done | software |  |  |
