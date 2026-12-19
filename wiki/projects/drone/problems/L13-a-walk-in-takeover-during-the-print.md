---
title: >-
  L13: A walk-in takeover during the print look-alike crossing followed the look-alike
category: projects
tags: [drone, problem, lock]
node: problem
id: L13
area: lock
status: waiting
track: software
blocked_by: "D1 (version 3.6's trained models)"
sources:
  - "conversation"
created: 2026-12-11T10:02:20Z
updated: 2026-12-15T21:59:17Z
summary: >-
  A walk-in takeover during the print look-alike crossing followed the look-alike
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# L13: A walk-in takeover during the print look-alike crossing followed the look-alike

## Problem and evidence

Round R028, `gt5_print_regain` run 1 (the print look-alike crossing, with `regain_doubt_s`): at 28 s a crossing doubted the locked track (evidence to -3); the wearer was confirmed again by 37.9 s; at 41.5 s, with the look-alike crossing close in front, the node logged "lock 5 (replaces empty 3)": the walk-in takeover moved the lock to a new track while the locked track had no box, and the run then spent 7.1 s on the look-alike before the 3 s stop. Other runs of R027b and R028 kept every crossing with this look-alike (79 of 80).

## Fix

Read the run frame by frame from 40 s: which person track 5 was, what the takeover rule checked; then require the new track's own answers (not "can't tell" or the doubt level) before a takeover when another person is within the crossing overlap.

## Test and pass mark

Three print look-alike sets (15 runs) with no wrong follow over 1 s.

## History

- 2026-12-11 05:05: found in round R028.
- 2026-12-11 05:15, the run read frame by frame from 40 s: track 5 was the print look-alike walking close in front (a box 380-410 px tall); the shirt and torso classifiers answered "target" on it at 0.6-1.0 for about a second (the look-alike problem C22, at near range), its evidence reached 4.1, and the moment the wearer's track 3 (evidence 20) was hidden behind it for one frame the takeover gave track 5 the lock. Fix built: `takeover_min_empty_s` (a locked track must have had no box for that long before another track may replace it; unit test `lock_takeover_waits_for_the_empty_track`). Round R029.
- 2026-12-11 05:45 (round R029): the takeover wait did not help (3 of 10 print look-alike runs with a wrong follow, against 2 of 10 without). The wrong runs come from the tracker swapping the two people where they overlap at the picture's edge and from the classifiers answering "target" on the print look-alike at close range on some frames, which keeps the evidence above the drop for 7-9 s. Waits for the next data version (C22: more of the other prints at the sizes where the wearer's print is only just readable). A lock-side option to try meanwhile: after a crossing doubt, count "not target" answers at the full clip (-3 a second) rather than -1.5, so a doubted track drops in about 2 s.
- 2026-12-11 05:55: a faster drop of clear answers is not the need (a doubted track already drops in 0.5 s on clear "not target"); the mixed answers are. Built `doubt_clip_pos` instead (target answers capped after a doubt); round R030.
- 2026-12-11 07:25 (round R030): the cap on "target" answers after a doubt did not help (4 of 10 print look-alike runs with a wrong follow, one of 15.1 s). Over R027b-R030 the print look-alike takes a wrong lock in 10 of 30 runs, whatever the lock option. Left to the data (C22 in the next version); no more lock options for it.
- 2026-12-15: version 3.6 is approved, so this waits for its trained models, not for the owner. Fix: its rows 3 (close look-alikes) and 5 (torso crops). Test: the same Gazebo crossings, 15 runs. If wrong follows stay after the classifiers pass offline, what is left is the tracker swapping two people who overlap at the picture's edge (R029).
- 2026-12-15: approved by the owner ("set it as approved"), as part of version 3.6. No further yes is needed: the 15 Gazebo crossings run when the version's models are trained (step 10 of [[projects/drone/plan/data-version-3-6-build|the build order]]).
- 2026-12-19 ([[projects/drone/rounds/R042-the-new-torso-classifier-in-the-simulated|R042]], [[projects/drone/findings/finding-251-in-the-simulated-follow-the-new|finding 251]]): still open. Runs with over 1 s on the print look-alike: 4 of 15 with today's pair, 5 of 15 with the new torso classifier, 6 of 15 with version 3.7's run 3 as well. With 3.7's the lock sat on the look-alike while the answer was "not target" 93% of the time: the hand-over to the wrong person is what is left there, not the answers.
- 2026-12-19: the owner: for the data side to solve, not a priority; on the logic side the look-alike does not hold back getting the drone operational and flying. No mark of a flight or a classifier waits for it any more.
