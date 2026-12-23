---
generated_by: tools/wiki_nodes.py index
title: >-
  Rounds: the iteration loop's rounds in order
category: projects
tags: [drone, index]
node: index
id: rounds
sources:
  - "local: tools/wiki_nodes.py"
created: 2026-12-09T23:00:00Z
updated: 2026-12-23T03:12:48Z
summary: >-
  Index of the round pages, a linked list from the first round to the latest; the latest is where the work stands. Rebuilt by tools/wiki_nodes.py index.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-23
---

# Rounds

One page per round of [[projects/drone/plan/iteration-loop|the iteration loop]], in order; each page links the round before and after it. Start a round with `python -I tools/wiki_nodes.py new round "title" --kind logic|simulator|data|model|measure`. Rebuilt by `tools/wiki_nodes.py index`. Back to the [[projects/drone/drone-project-overview|project hub]].

**Latest:** [[projects/drone/rounds/R044-the-averaged-main-classifier-with-the-new|R044]] (done): The averaged main classifier with the new torso classifier, on the chain and in flight

| Round | What | Kind | Status | Call |
|---|---|---|---|---|
| [[projects/drone/rounds/R001-gazebo-baseline-with-todays-models|R001]] | Gazebo baseline with today's models | measure | done | record kept; comparison replaced after R002 |
| [[projects/drone/rounds/R002-one-flight-profile-for-the-camera-the|R002]] | One flight profile for the camera, the heights and the follow distance | simulator | done | adopted |
| [[projects/drone/rounds/R003-follow-distances-from-9-m-to-2|R003]] | Follow distances from 9 m to 2 m, control only | measure | done | 6 m passes; 4 m nearly; 3 m and 2 m fail on the gap |
| [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]] | Close follow at 2.5 m behind and 2 m up: protect the gap | logic | done | adopted for the gap; distance band not met |
| [[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]] | Hold the distance at 2.5 m behind: dead band, slow correction, short fit, feet offset | logic | done | rejected as a bundle; two causes found |
| [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]] | Braking room and a later fade: second try at holding the distance | logic | done | adopted for holding the distance; the 1.3 m floor not reached |
| [[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting|R007]] | Height from the picture against a drifting height reading | logic | done | adopted: height held from the picture |
| [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] | The node cuts the classifier's crop as training does | logic | done | adopted: back views no longer called not target |
| [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] | The matched crop under the per-second lock rule | logic | done | kept as a candidate: 2 of 5 runs pass; one 4 s wrong follow |
| [[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead|R010]] | The tracker waits through a cover instead of following the showing part | logic | done | adopted: no run ended at a crossing; 4 of 5 pass |
| [[projects/drone/rounds/R011-crossing-doubt-the-look-alike-world-and|R011]] | Crossing doubt, the look-alike world and the classifier at 2.5 m, under both lock rules | logic | done | adopted: per-second rule with crossing doubt as the default |
| [[projects/drone/rounds/R012-the-torso-crop-in-gazebo|R012]] | The torso crop in Gazebo | data | done | rejected as flown; torso only when unsure flown again (R012b) |
| [[projects/drone/rounds/R013-no-identity-answer-for-covered-or-cut|R013]] | No identity answer for covered or cut-off boxes | logic | done | skip-covered works (L5 done), off by default; skip-cut not needed |
| [[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|R014]] | The torso crop only where the whole crop can't tell | data | done | adopted with the classifier (when_unsure) |
| [[projects/drone/rounds/R015-the-classifier-set-in-the-textured-world|R015]] | The classifier set in the textured world | simulator | done | the background does not change the classifier |
| [[projects/drone/rounds/R016-a-faster-turn-the-lens-tilt-and|R016]] | A faster turn, the lens tilt and the turn feed-forward in the close follow | logic | done | tilt with feed-forward helps; turn limit alone does not |
| [[projects/drone/rounds/R017-the-evidence-floor-and-the-held-state|R017]] | The evidence floor and the held state after a drop | logic | done | rejected as flown; hold changed and flown again |
| [[projects/drone/rounds/R018-the-lens-tilt-and-the-turn-feed|R018]] | The lens tilt and the turn feed-forward at the goal's turn limit, and the engage distance | logic | done | adopted into the goal's limits |
| [[projects/drone/rounds/R019-figures-that-turn-at-most-90-degrees|R019]] | Figures that turn at most 90 degrees a second | simulator | done | no difference; S4 done |
| [[projects/drone/rounds/R020-the-pi-speed-follow-with-and-without|R020]] | The Pi-speed follow with and without render load | logic | done | the r020 failures came from the render load; the adopted stack holds at the Pi's speed |
| [[projects/drone/rounds/R021-version-3-5s-pilot-classifier-in-gazebo|R021]] | Version 3.5's pilot classifier in Gazebo | logic | done | no difference in Gazebo; the offline scores decide, and they reject the pilot |
| [[projects/drone/rounds/R022-gps-error-with-one-run-per-px4|R022]] | GPS error with one run per PX4 start | logic | done | the follow fails under GPS error (0 of 6, against 2 of 2 without); S8 measured |
| [[projects/drone/rounds/R023-no-backing-away-from-a-departing-person|R023]] | No backing away from a departing person | logic | done | no gain; the option stays off |
| [[projects/drone/rounds/R024-the-persons-speed-kept-while-it-rises|R024]] | The person's speed kept while it rises | logic | done | a small gain at most; the option stays off |
| [[projects/drone/rounds/R025-the-node-on-its-config-files-alone|R025]] | The node on its config files alone | logic | done | the config files fly the adopted stack; P6 done |
| [[projects/drone/rounds/R026-far-walkers-behind-the-wearer-are-not|R026]] | Far walkers behind the wearer are not crossings | logic | done | adopted (crossing_min_height_ratio = 0.7 in both config files) |
| [[projects/drone/rounds/R027-camera-noise-and-the-print-look-alike|R027]] | Camera noise and the print look-alike in Gazebo | logic | done | noise changes nothing; the print look-alike exposes a fault at the start (L12), fixed in R028 |
| [[projects/drone/rounds/R028-doubt-on-regaining-a-track-after-a|R028]] | Doubt on regaining a track after a gap | logic | done | adopted (regain_doubt_s = 1.0); L12 done; a different fault found (L13) |
| [[projects/drone/rounds/R029-a-takeover-waits-for-the-empty-track|R029]] | A takeover waits for the empty track | logic | done | rejected (takeover_min_empty_s stays off); L13 waits for the data (C22) |
| [[projects/drone/rounds/R030-target-answers-capped-after-a-doubt|R030]] | Target answers capped after a doubt | logic | done | rejected (doubt_clip_pos stays off); L13 waits for the data |
| [[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify|R031]] | Audit real and rendered coverage and specify paired Blender scenes | data | done | adopted |
| [[projects/drone/rounds/R032-reproduce-gazebo-outcomes-and-audit-truth-joins|R032]] | Reproduce Gazebo outcomes and audit truth joins offline | simulator | done | adopted |
| [[projects/drone/rounds/R033-add-versioned-scenarios-and-isolated-gazebo-attempts|R033]] | Add versioned scenarios and isolated Gazebo attempts | simulator | done | adopted |
| [[projects/drone/rounds/R034-score-framing-with-the-captured-camera-and|R034]] | Score framing with the captured camera and establish course baselines | simulator | done | adopted |
| [[projects/drone/rounds/R035-compare-the-as-built-camera-with-the|R035]] | Compare the as-built camera with the matched landscape baseline | simulator | done | adopted |
| [[projects/drone/rounds/R036-verify-fixed-camera-visibility-controls-against-gazebo|R036]] | Verify fixed-camera visibility controls against Gazebo images | simulator | done | adopted |
| [[projects/drone/rounds/R037-probe-timestamped-gazebo-segmentation-on-animated-actors|R037]] | Probe timestamped Gazebo segmentation on animated actors | simulator | done | adopted |
| [[projects/drone/rounds/R038-compare-tree-occlusion-against-the-clear-semantic|R038]] | Compare tree occlusion against the clear semantic baseline | simulator | done | adopted |
| [[projects/drone/rounds/R039-measure-alternate-print-foreground-cover-with-separate|R039]] | Measure alternate-print foreground cover with separate actor masks | simulator | done | adopted |
| [[projects/drone/rounds/R040-audit-recorded-moving-camera-look-alike-identity|R040]] | Audit recorded moving-camera look-alike identity events | simulator | done | adopted |
| [[projects/drone/rounds/R041-smoke-test-the-moving-portrait-foreground-crossing|R041]] | Smoke test the moving portrait foreground crossing | simulator | done | needs data |
| [[projects/drone/rounds/R042-the-new-torso-classifier-in-the-simulated|R042]] | The new torso classifier in the simulated follow, with today's main classifier and with version 3.7's run 3 | data | done | needs data |
| [[projects/drone/rounds/R043-the-classifiers-for-the-drone-the-new|R043]] | The classifiers for the drone: the new torso classifier in the flights of the follow logic | data | done | adopted |
| [[projects/drone/rounds/R044-the-averaged-main-classifier-with-the-new|R044]] | The averaged main classifier with the new torso classifier, on the chain and in flight | data | done | rejected |
