---
title: >-
  Finding 109: Gazebo cannot rank shirt classifiers
category: projects
tags: [drone, finding, audit]
node: finding
id: 109
number: 109
status: recorded
sources:
  - "conversation"
created: 2026-12-11T00:03:25Z
updated: 2026-12-11T00:03:25Z
summary: >-
  Gazebo cannot rank shirt classifiers
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 109: Gazebo cannot rank shirt classifiers

*Written 2026-12-10 19:10 from rounds R021 and R021b and the earlier Gazebo findings; the owner asked why.*

## What was found

In round [[projects/drone/rounds/R021-version-3-5s-pilot-classifier-in-gazebo|R021]] the version 3.5 pilot classifier, which offline finds 51% of targets at 2% wrong accepts against 68% for the version 3.3 pilot ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]]), flew exactly as well as the adopted classifier: hover 5 of 5, look-alike world 5 of 5, the 2.5 m follow 3 of 3 at both speeds. A test that cannot see a 17-point gap cannot choose between classifiers. Five reasons, each measured:

1. **The lock absorbs the classifier's mistakes.** The per-second rule sums the evidence over time and caps it at 20; scattered wrong answers among right ones do not drop it, and "can't tell" adds nothing either way ([[projects/drone/findings/finding-052-in-gazebo-the-per-second-lock|finding 52]], [[projects/drone/findings/finding-093-with-the-per-second-lock-rule|finding 93]]). The lock only fails when a classifier says "not target" for seconds on end, which neither classifier did here. Rounds judge the lock, so they pass both.
2. **The course asks few questions.** One wearer, a few walkers in other colours, one look-alike in the look-alike world, the same five walks every run. The offline tests hold thousands of crops over 13 places, seven kinds of weather, body states and five look-alike garments, including the blue long-sleeve with another print that the version 3.5 pilot accepts 70% of the time; Gazebo has no such person.
3. **The Gazebo figure is close to the renders for the whole-person crop, not for the torso crop.** After the node's crop was cut as in training (R008), the classifier reads the Gazebo figure within the renders' range: backs "not target" 0%, fronts 98% and sides 100% at 7-9 m, far fronts 87-88% (problem S2, closed 2026-12-10). The torso crop still reads the figure's back "not target" about twice as often as the renders' (finding 94), and side views at small sizes were not compared. So the figure is no longer the main reason; reasons 1, 2, 4 and 5 are, and a better figure would not remove them.
4. **Gazebo's camera is ideal.** No noise, blur, exposure or compression ([[projects/drone/findings/finding-027-gazebos-camera-is-an-ideal-99-7|finding 27]]); the offline tests add all four, where classifiers differ most.
5. **Few, repeated samples.** Five runs of the same walks give about 600 seconds of the target in view, mostly at 6-8 m in hover and from behind in the follow; the differences between classifiers sit in fronts and sides at other distances and in the look-alikes.

What Gazebo does judge: the lock rule, the tracker at crossings, the follow's distance and turns, timing at the Pi's speed, GPS error, and whether a classifier makes the lock drop (a long run of "not target" answers, as the per-frame crop did in [[projects/drone/findings/finding-086-the-node-cut-the-classifiers-crop|finding 86]]).

## Record

- Rounds R021 (`tools/audit/results/2026-12-10/chain_r021/`), R021b (`chain_r021b/`); offline scores in the version 3.5 MANIFEST's "Pilot results".
- Every round's gates note says the same: "the Gazebo sets judge the lock and the flight, not the classifier".

## Leads to

Classifiers are chosen offline: the scoreboard, the operating points, the slices, the distance report and video test set 2 ([[projects/drone/problems/C6-a-second-video-test-set-with-the|C6]]). A Gazebo round after that only checks that the chosen classifier does not make the lock drop. Closing [[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]]'s figure test would let Gazebo judge side views; it is not needed to choose a classifier.
