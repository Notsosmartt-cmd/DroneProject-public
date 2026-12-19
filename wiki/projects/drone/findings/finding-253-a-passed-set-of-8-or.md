---
title: >-
  Finding 253: A passed set of 8 or 12 flights proves less than it looks
category: projects
tags: [drone, finding, audit]
node: finding
id: 253
number: 253
status: recorded
sources:
  - "conversation"
created: 2026-12-19T07:03:34Z
updated: 2026-12-19T07:03:34Z
summary: >-
  8 of 8 shows only that at least 69% of such flights are good (95% sure); a program good in 90% of flights passes both crouch sets and the straight line 12% of the time. Verdicts need more flights, or a fast simulator.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 253: A passed set of 8 or 12 flights proves less than it looks

## What was found

Worked out from the binomial distribution, for the marks in use. How often a program passes, if this share of all such flights would be good:

| Good in | 8 of 8 | 11 of 12 | 10 of 12 | Two crouch sets and the straight line |
|---|---|---|---|---|
| 80% | 17% | 27% | 56% | 1% |
| 90% | 43% | 66% | 89% | 12% |
| 95% | 66% | 88% | 98% | 39% |
| 98% | 85% | 98% | 100% | 71% |

And the other way round, all flights of a set good means, 95% sure, good in at least: 69% (8 flights), 78% (12), 83% (16), 90% (28), **95% (59)**, 97% (100).

**It has happened here.** `low14` and `low15` were 8 of 8 each on first37; the same cases on first39 gave 8 of 8 and 7 of 8, and the fault was as old as the shoulders ([[projects/drone/findings/finding-250-behind-a-wall-the-distance-jumps|finding 250]]). 7, 10 and 9 of 12 in the turning walks (`walk38`, `walk39`, `walk40`) are too close to each other to rank the three programs by the count alone.

**What follows from it:**
- The marks stay as they are: they are not loosened, and a miss is still looked into. But a passed set is a check, not a proof of how often it works.
- Compare two programs on the same cases, flight by flight, and on measured amounts (distance, lowest height, time too far), not on the count alone.
- Adding flights until the count looks right is not a test. Decide the number, or the rule for stopping, before flying.
- Real numbers of flights are only in reach without pictures: [[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]].

The flights of a set are chosen cases, not a random draw, so the table is a guide to size, not an exact chance.

## Record

- The sums: binomial, one-sided; `0.05 ** (1/n)` for a set without a miss.

## Leads to

[[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]], [[references/drone-faster-simulation-testing-research]]
