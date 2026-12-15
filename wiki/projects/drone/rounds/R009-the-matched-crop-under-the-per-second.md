---
title: >-
  R009: The matched crop under the per-second lock rule
category: projects
tags: [drone, round, logic]
node: round
id: R009
seq: 9
kind: logic
status: done
prev: "[[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as]]"
when: 2026-12-10 00:55-01:04
call: kept as a candidate: 2 of 5 runs pass; one 4 s wrong follow
next: "[[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead]]"
sources:
  - "conversation"
created: 2026-12-10T05:55:19Z
updated: 2026-12-10T07:01:00Z
summary: >-
  The hover-and-turn sets with the matched crop of R008 under the per-second lock rule, which needs seconds of not-target answers to drop, to see whether the lock now survives a person crossing in front.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# R009: The matched crop under the per-second lock rule

← [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] · [[projects/drone/rounds/rounds|all rounds]] · [[projects/drone/rounds/R010-the-tracker-waits-through-a-cover-instead|R010]] →

**Kind:** logic · **Status:** done · **Call:** kept as a candidate: 2 of 5 runs pass; one 4 s wrong follow

## What changes and why

After [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] every lock drop came from a person crossing in front of the target for under a second. The per-frame rule drops within two frames of a clear "not target". The per-second rule (in the node since 2026-12-08, `evidence_mode = per_second`, not the default) needs about 4 s of steady "not target" to drop. In round R001 it failed because the back view kept leaking "not target" into the evidence; with the matched crop the back reads "can't tell" with no "not target" share, so that leak should be gone ([[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]], [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]]).

Only the lock rule changes: `evidence_mode=per_second evidence_rate_hz=4 evidence_cap=20 evidence_clip_neg=1.5 lock_drop_at=-6`.

## How it is judged

The same set as [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] (5 runs of 125 s). Marks: the run lasts, back views held, crossings kept, and no wrong follow over 1 s (the per-second rule's known risk is following the wrong person for seconds after the tracker swaps two people, [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]).

## Results

The set of [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] with only the lock rule changed (00:55-01:04, 5 runs).

| | Per-second rule (this round) | Per-frame rule (R008) |
|---|---|---|
| Runs passed (125 s) | 2 of 5 | 0 of 5 |
| How long the runs lasted | 124, 125, 55, 20, 5 s | 20, 23, 25, 48, 80 s |
| Lock on the target while in view | 98% | 93% |
| Lock on the target during back views | 95% | 78% |
| Crossings that dropped the lock for "not target" | 0 of 28 | 6 of 18 |
| Back views held | 9 of 11 | 2 of 7 |
| Wrong follows over 1 s | 1 (4.0 s) | none |

What ended the three short runs, from the logs:

- **55 s and 20 s runs:** the second person covered the target (92%); the tracker's track for the target broke and a new track started on them with no evidence; the target's back was turned, so the new track read "can't tell"; the node stopped 3 s later ([[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]]).
- **5 s run:** at a close crossing in the first seconds the tracker swapped the two people's track numbers ([[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]]). The lock's track was then the second person; the per-second rule took 3.5 s of "not target" at 1.00 to drop it, while the drone turned after them, and by then the target had left the picture. Wrong follow 4.0 s.

## Call

**Kept as the candidate, not made the default.** With the matched crop the per-second rule no longer drains on the target's back (back views read "can't tell" 98%, "not target" 0%) and it rides out a person crossing in front. These are the first runs to last the full time with the shirt classifier in the loop. It cannot be the default while a tracker swap makes it follow the wrong person for 4 s.

- Next: [[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]] and [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] (the track through a crossing), then the same set again and the look-alike set, then the decision [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]].
- [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]]: the drain on the back is gone in this set; the follow sets and the video test replays are left.

## Problems touched

[[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]], [[projects/drone/problems/L5-a-person-crossing-in-the-classifiers-crop|L5]], [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]], [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]], [[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]]

## Outputs

- Chain folder `~/node_logs/chain_20261210_r009/`
- `tools/audit/results/2026-12-10/chain_r009/`
