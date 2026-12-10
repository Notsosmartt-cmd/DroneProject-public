---
title: >-
  Finding 88: With the matched crop the per-second lock rule holds the lock through back views and crossings and 2 of 5 runs last the full time; a tracker swap and a broken track end the others
category: projects
tags: [drone, finding, audit]
node: finding
id: 88
number: 88
status: recorded
when: 2026-12-10 00:55-01:04
sources:
  - "local: tools/audit/results/2026-12-10/chain_r009/"
  - "local: tools/audit/results/2026-12-10/chain_r008/"
created: 2026-12-10T06:06:33Z
updated: 2026-12-10T06:06:33Z
summary: >-
  Per-second lock rule with the matched crop: lock on the target 98% of the time and 95% of back-view time, no crossing dropped it for not target (0 of 28), 2 of 5 runs lasted 125 s; two runs ended when a crossing broke the target's track, one after a tracker swap caused a 4 s wrong follow.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 88: With the matched crop the per-second lock rule holds the lock through back views and crossings and 2 of 5 runs last the full time; a tracker swap and a broken track end the others

*Measured in [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|round R009]], 2026-12-10 00:55-01:04.*

## What was found

Hover and turn at 2 m in the Grass and trees copy, the people ported from the renders, the profile camera, the 128 px shirt classifier with the crop cut as training cuts it, 5 runs of 125 s under each lock rule.

| | Per-second rule | Per-frame rule (round R008) |
|---|---|---|
| Runs passed | 2 of 5 | 0 of 5 |
| Lock on the target while in view | 98% | 93% |
| Lock on the target during back views | 95% | 78% |
| Crossings that dropped the lock for "not target" | 0 of 28 | 6 of 18 |
| Wrong follows over 1 s | 1 (4.0 s) | none |

- **The drain on the back view is gone.** Under this rule in round R001 every drop came in full view of the target's back, at 1.2-1.7 a second of evidence. With the matched crop the back reads "can't tell" on 98% of frames and "not target" on none, and no lock was dropped on a back view.
- **A person crossing in front no longer drops the lock by the classifier's answer** (0 of 28), but twice it broke the target's track: the tracker started a new track on the target with no evidence, their back was turned, and the node stopped 3 s later.
- **The one wrong follow** came from the tracker swapping the two people's track numbers at a close crossing in the first seconds: the rule needed 3.5 s of "not target" at 1.00 to let go, and the drone turned after the wrong person for 4.0 s.

## Record

- Flown 00:55-01:04; node build `~/build/shirt_node_chain` (79 unit tests, 725 checks); classifier `cls_v3.2_a_128` seed 1; `evidence_mode=per_second evidence_rate_hz=4 evidence_cap=20 evidence_clip_neg=1.5 lock_drop_at=-6`.
- Saved output: `tools/audit/results/2026-12-10/chain_r009/` (and `chain_r008/` for the per-frame rule).
- Limits: 5 runs a rule, one classifier seed, one world, one second person; the look-alike set and the follow sets have not been flown with this pair of settings.

## Leads to

[[projects/drone/problems/L10-a-person-crossing-in-front-breaks-the|L10]] (new: the lock does not pass to the new track), [[projects/drone/problems/L9-the-tracker-swaps-two-peoples-track-numbers|L9]] (the swap, now with a measured 4 s wrong follow), [[projects/drone/problems/L7-which-lock-rule-is-the-default|L7]] (the default rule: not decided), [[projects/drone/problems/L1-the-lock-drains-on-the-targets-plain|L1]] (the drain is gone in this set), [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]].

## Links

- Index: [[projects/drone/findings/findings|all findings]]
