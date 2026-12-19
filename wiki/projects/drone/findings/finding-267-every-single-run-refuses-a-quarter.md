---
title: >-
  Finding 267: Every single run refuses a quarter to four in ten of the wearer's real back views outright; version 3.7 refuses no fewer than 3.2, the five-run average the fewest
category: projects
tags: [drone, finding, audit]
node: finding
id: 267
number: 267
status: recorded
sources:
  - "conversation"
created: 2026-12-19T15:58:11Z
updated: 2026-12-19T15:58:11Z
summary: >-
  Every single run refuses a quarter to four in ten of the wearer's real back views outright; version 3.7 refuses no fewer than 3.2, the five-run average the fewest
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 267: Every single run refuses a quarter to four in ten of the wearer's real back views outright; version 3.7 refuses no fewer than 3.2, the five-run average the fewest

*2026-12-19, 10:58. The other session flew the fast simulator with the shirt answered as on the real back views ([[projects/drone/findings/finding-262-the-real-crops-by-view-and|finding 262]]): "can't tell" from behind costs the follow nothing, "not target" does; the straight follow falls from 93 to 74% good ([[projects/drone/findings/finding-266-with-the-shirt-answered-as-on|finding 266]]). So counted here: how often each main classifier answers "not target" on the real crops of the wearer. Top answers at the drone's 128 px, the pair with the new torso classifier. Test labels only; nothing is picked or tuned.*

## What was found

729 real crops of the wearer (154 back views), 3,739 of strangers:

| Main classifier | Back views: target | can't tell | **refused** | Front and side refused | Strangers called target |
|---|---|---|---|---|---|
| today's: version 3.2 run 1 | 42% | 31% | **27%** | 19% | 2.9% |
| version 3.2, runs 2 to 5 | 25 to 39% | 34 to 40% | **27 to 37%** | 18 to 27% | 1.9 to 4.8% |
| version 3.7, five runs kept by validation | 37 to 52% | 19 to 31% | **29 to 41%** | 17 to 19% | 1.9 to 4.3% |
| version 3.7, three runs with the last 4 epochs averaged | 41 to 44% | 21 to 26% | **30 to 38%** | 15 to 17% | 2.2 to 2.5% |
| **version 3.7, five runs averaged into one** | **52%** | 29% | **19%** | 18% | **1.2%** |

- **Version 3.7 does not refuse fewer real back views than version 3.2** at 128 px by its top answer. Its gain on the real photos is in the order of its answers (the wearer above strangers at a cut-off), not in fewer outright refusals.
- **The five runs averaged into one model refuse the fewest back views and call the fewest strangers target**, better than every single run on both. This is the `avg` arm of round R044, flying now.
- Averaging a run's last 4 epochs ([[projects/drone/findings/finding-263-a-run-kept-by-validation-is|finding 263]]) steadies a run and does not change its refusals.
- Front and side views are refused in 15 to 27%: a refusal is not only a matter of the back.

## What this does not show

- The node does not go by the top answer alone; on the real clips the five-run average held the lock 62.0% of the time against 68.3% for today's run (round R044). The flights judge.
- One wearer, two days; single crops, not stretches of video.

## Record

`python tools/audit/real_refusals.py`: `tools/audit/results/2026-12-19/real_refusals.txt`; today's pair by view and size: `real_pair_answers_by_view.txt` there.

## Leads to

[[projects/drone/plan/data-version-next|The next version]]: row 1's mark counts refusals of back views, not only finds. [[projects/drone/rounds/R044-the-averaged-main-classifier-with-the-new|R044]].
