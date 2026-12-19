---
title: >-
  Finding 268: Refusals counted a third while nobody else is in view keep the lock and cost nothing with strangers
category: projects
tags: [drone, finding, audit]
node: finding
id: 268
number: 268
status: recorded
sources:
  - "conversation"
created: 2026-12-19T16:53:24Z
updated: 2026-12-19T16:53:24Z
summary: >-
  On the real clips refusals of the wearer flicker but keep coming back for 3 to 10 s. With that pattern the follow lets go in 1 of 5 straight walks. Counted a third, only while nobody else is in view: straight walks 71 to 99% good with the new search, and no second more on strangers on the clips.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 268: Refusals counted a third while nobody else is in view keep the lock and cost nothing with strangers

## What was found

**How long a refusal lasts** (the node's replay of the real clips, 5,453 pictures of the wearer's own track at ten a second, `tools/audit/real_answer_runs.py`). Single runs are short, 0.2 s in the middle, 5.3 s the longest. But a wearer refused now is refused again in 71% of cases 0.1 s later, 53% at 1 s, 51% at 3 s, 37% at 5 s, 23% at 10 s, against 8 to 22% when not refused. [[projects/drone/findings/finding-266-with-the-shirt-answered-as-on|finding 266]] had assumed that an answer stays a second, which was too kind.

**What that does to the follow** (fast simulator, `FAST_STAY=7 FAST_FLICKER=0.26`, shares by view as counted; 120 or 180 flights a set, sets and seeds not used for choosing):

| Good (let go for good) | Straight line (`line18`) | Back to the drone at the start | High walls (`low22`) |
|---|---|---|---|
| Settings until now | 71% (18%) | 58% (26%) | 84% (16%) |
| Refusals counted a third | 89% (0) | 88% (6%) | 100% (0) |
| and the new search ([[projects/drone/findings/finding-264-lost-straight-ahead-the-drone-turned|finding 264]]) | **99% (1%)** | **94% (5%)** | **100% (0)** |
| the same, shares of the single crops, which are harsher | 98% (2%) | 87% (12%) | 100% (0) |
| the same, answers as in Gazebo | 98% (0) | 100% (0) | 100% (0) |

**With strangers about it must not be so** (the seven real clips, the node's own chain): counted a third always, the lock is on somebody else for **65 s instead of 35**. Counted a third only while nobody else has been in view for 2 s: **35 s, as before**, and on the wearer 69.4% (69.3%). That is the rule built: `identity_alone_against = 0.33` (first51). 0.2 does the same.

The values were chosen in the simulator; the clips only judged them.

## Record

- `tools/audit/results/2026-12-19/real_answer_runs_now_torso2.txt`, `real_chain_clip_neg.log`, `real_chain_alone.log`; fast simulator seeds 81000 (choosing) and 91000 (judging).

## Leads to

[[projects/drone/problems/L20-real-back-views-of-the-wearer-are|L20]]
