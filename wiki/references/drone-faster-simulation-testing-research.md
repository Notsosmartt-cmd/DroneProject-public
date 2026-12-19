---
title: >-
  Faster simulator testing: what others do, and what fits our follow tests
category: references
tags: [drone, simulation, testing, px4, gazebo, research]
sources:
  - "https://docs.px4.io/main/en/sim_gazebo_gz/"
  - "https://arxiv.org/abs/2503.24172"
  - "https://arxiv.org/abs/2309.12474"
  - "https://arxiv.org/abs/1902.01909"
  - "https://arxiv.org/abs/2011.02559"
  - "https://arxiv.org/abs/2503.10966"
  - "https://arxiv.org/abs/2603.13616"
  - "https://arxiv.org/abs/2601.05449"
created: 2026-12-19T07:10:00Z
updated: 2026-12-19T07:10:00Z
summary: >-
  Read 2026-12-19: a cheap simulator first and Gazebo to confirm (done for PX4, about ten times faster), searching for failures instead of random cases, and tests that stop when the answer is clear. Speeding Gazebo up does not fit our camera tests.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.65
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Faster simulator testing: what others do, and what fits our follow tests

Looked up on 2026-12-19, when the owner asked why testing takes so long. Our own measurements: [[projects/drone/findings/finding-252-how-fast-the-simulator-testing-went|finding 252]], [[projects/drone/findings/finding-253-a-passed-set-of-8-or|finding 253]]. What is built from it: [[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]].

Two papers were read in their web version (marked R); the others only through search results, so their numbers are second-hand.

## A cheap simulator first, the expensive one to confirm
- **PX4 obstacle avoidance** (R, arXiv 2503.24172): the same planner is run in a simple path simulator with drawn depth pictures, about ten times faster than PX4 with Gazebo. Only tests predicted to come within 1.5 m of an obstacle are flown in Gazebo. It won two UAV testing competitions in 2025. Not stated: the total time saved, and how well the simple simulator's predictions matched.
- **A car in a driving simulator** (R, arXiv 2309.12474): learns which cheap settings of the simulator still give the same outcome; failures found up to 18 times faster.
- **For us:** the closest fit, and the one that was chosen.

## Search for failures
- **Adaptive stress testing** (arXiv 1902.01909, a car at a pedestrian crossing): a search steered towards likely failures, because random cases seldom hit rare ones. Another study, of an aircraft flight-management predictor, found more failures that way than by random sampling (arXiv 2011.02559).
- **For us:** the second step, once the fast simulator is believed.

## Stop when the answer is clear
- **Sequential tests for comparing two robot programs:** up to 40% fewer trials than other sequential methods (arXiv 2503.10966), and more again when a measured amount is compared instead of pass or fail (arXiv 2603.13616). Both warn, or imply, that adding trials after looking at a fixed test is not valid.
- **For us:** compare measured amounts on the same cases; fix the rule for stopping before flying.

## Speeding Gazebo up
- **PX4's documentation:** the simulator can run faster than real time (`PX4_SIM_SPEED_FACTOR`), about 6 to 10 times on a strong desktop; Gazebo and PX4 stay in step. Nothing is said about cameras that must be drawn.
- **For us:** not a quick win. The node and the radio script run on the real clock, and every picture has to be drawn and looked at.

## Results that differ between identical runs
- Simulators for cars gave different verdicts for the same test in up to about a third of cases in one study found by the search. A study that tested PX4 in simulation and in the field found strong but not perfect agreement (arXiv 2601.05449).
- **For us:** disturbed flights are found by their picture rate and flown again ([[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]).
