---
title: >-
  Finding 252: How fast the simulator testing went, and where its time was lost
category: projects
tags: [drone, finding, audit]
node: finding
id: 252
number: 252
status: recorded
sources:
  - "conversation"
created: 2026-12-19T07:03:34Z
updated: 2026-12-19T07:03:34Z
summary: >-
  359 simulated flights from 2026-12-18 00:00 to 2026-12-19 01:57: 18 an hour one at a time, 49 in slots; 9.5 of 20 hours had no flight finish for over 10 minutes; 61 of them set aside.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 252: How fast the simulator testing went, and where its time was lost

## What was found

Counted from the flight folders, 2026-12-18 00:00 to 2026-12-19 01:57: 298 flights kept, 61 set aside.

| | One at a time (to 23:17) | In slots (from 23:17) |
|---|---|---|
| Flights kept | 187 | 111 |
| Time from first to last | 19.9 h | 2.3 h |
| Of it, gaps of over 10 min without a flight finishing | **9.5 h** | 0 |
| Flights an hour while flying | 18 | **49** |

Where the time goes:
1. **Real time.** A case takes 2 to 2.5 minutes of simulator time, plus the start and the copying. In the straight-line and crouch cases the wearer stands until second 58 or 60, and Follow begins at about second 18: some 40 s of standing in each.
2. **One after another**, until [[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]].
3. **An idle simulator.** 9.5 h of the first 20 h: no next set was queued while code was written, replays ran or results were read.
4. **61 of 359 flights set aside (17%)**, nearly all for their picture rate. 52 of them were flown one at a time, beside other jobs: the same case up to 6 times in a row.
5. **Set after set for one idea.** Seven crouch sets (`low9` to `low15`) were flown one after another, each waiting for the last one's verdict.

What made it faster, by measure: slots and the person finder on the graphics card (46 min to 11 for the same 12 flights); replays of recorded flights on the Pi (about 150 flights in under a minute), which choose between ideas but cannot show what the drone would do next, since the recorded drone does not react.

## Record

- `sim/flights/takeoff/*/*/result.json` (times), `sim/flights/takeoff/disturbed/`, `slots.csv` of each set.

## Leads to

[[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]], [[projects/drone/findings/finding-253-a-passed-set-of-8-or|finding 253]], [[references/drone-faster-simulation-testing-research]]
