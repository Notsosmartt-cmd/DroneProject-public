---
title: >-
  The iteration loop: how a change is tried, scored and fed back
category: projects
tags: [drone, plan]
node: plan
id: iteration-loop
status: current
replaces: "roadmap step 13 as written in docs/STAGED_PLAN.md on 2026-12-09 (the sequential test chain)"
sources:
  - "conversation:2026-12-09"
created: 2026-12-10T04:07:31Z
updated: 2026-12-10T04:07:31Z
summary: >-
  How the project iterates: a round is one change of one kind, run through the same stations and scored on the same marks; three lanes by cost (replay, Gazebo, a data version); every round leaves a page and updates the problems.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# The iteration loop

**Status:** current. Rounds flown so far: [[projects/drone/rounds/rounds|the rounds index]]. What is next: [[projects/drone/plan/work-order-software|the software work order]] (its Ready section). Back to the [[projects/drone/drone-project-overview|project hub]].

Every change, whether to the data, a model, the node's logic or the simulator, goes through the same stations, is scored on the same marks, and leaves its failures where the next round picks them up. One session runs the loop with background jobs. No flights are played back in Blender: Blender renders the training data, and Gazebo with good-enough assets tunes the logic (the owner, 2026-12-09).

## A round

- One change of **one kind**: data, model, logic or simulator. Two kinds are never changed in one round, or the result cannot be read.
- Written before it runs: what changes, what it should improve, on which marks and against which earlier round it is judged.
- It has a page (`python -I tools/wiki_nodes.py new round "title" --kind logic`), numbered in order and linked to the round before it. The number identifies it, not the date.
- It ends with a call: adopted, rejected, or needs data.
- **A changed simulator is a round of its own**, and the baseline sets are flown again after it: results from before and after a simulator change are never compared.

## Three lanes, by cost

A round runs in the cheapest lane that can answer its question, and only its winner moves to the next lane.

| Lane | Cost | What runs | Tools |
|---|---|---|---|
| Replay | minutes | a change to the lock or the tracker, replayed over saved recordings | `tools/audit/lock_replay.py`, `vision_replay` |
| Gazebo | about an hour | closed-loop sets | `tools/chain_gazebo_leg.sh` |
| Data | hours to a day; only a version the owner has agreed | render, train, then both lanes above | `sim/shirt_render/batch_sizes.py`, `tools/audit/scoreboard.py` |

## The stations, in order

A round that changes no data starts at station 4 with the last round's models.

| # | Station | What happens | Tools | Built? |
|---|---|---|---|---|
| 0 | Pick and write the round | from the Ready section of [[projects/drone/plan/work-order-software|the software work order]] (never a hardware or waiting item) |the work order]] and [[projects/drone/problems/problems|the problems index]] | `tools/wiki_nodes.py new round` | yes |
| 1 | Check the instruments | the flight profile agrees everywhere; the node's unit tests pass and the build is newer than its sources; the pools list; no other simulation runs; a stamp of the simulator is written into the round's folder | `tools/chain_gates.sh` | yes, except the Gazebo figure test ([[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]]) |
| 2 | Data (data rounds only) | smoke test, calibration batch, pilot and its validation batch at the standard sizes; label audit, near-copy check, coverage of the flown viewpoints; after the first stills and their crops, the dry run of the whole chain before the long steps | `sim/shirt_render/batch_sizes.py`, `docs/DATA_POOLS.md`, `tools/chain_dry_run.sh` | yes |
| 3 | Train | five seeds; the chosen seed exported for the Pi | `tools/audit/scoreboard.py` | yes |
| 4 | Score without flying | still crops at matched thresholds, split by view angle, size and look-down angle; the video test; the replays | `tools/audit/operating_point.py`, `tools/audit/view_angle_scores.py` | yes |
| 5 | Fly the Gazebo sets | hover and turn, the look-alike, crossings, camera noise, the follow at the profile's distance, at the PC's speed and the Pi's, with the Pi's own models | `tools/chain_gazebo_leg.sh` | yes |
| 6 | Read the results | one table per set on the same marks every round; a timeline of every lock drop; the flown viewpoints; the difference from the last round and the baseline | `tools/chain_gazebo_score.sh`, `tools/audit/lock_drop_timeline.py`, `tools/audit/ladder_report.py`, `tools/flown_viewpoints.py` | the difference from the last round is not built |
| 7 | Feed back | each failure becomes a problem page (or a line in an existing one) with its finding; the round's page gets its results and its call; at the end of a chain the problems found on the way (status `found`) are evaluated and moved into the work order (`wiki/AGENTS.md`, "Issues found while working"); the indexes are rebuilt | `tools/wiki_nodes.py new problem --found-in`, `set`, `index` | yes |

## What a round leaves

Its page with the card, the results and the call; its outputs under `tools/audit/results/<date>/<name>/`; the wall time of every station; the problem pages it touched, updated. A round without these did not happen.

## Not built yet

- One command that runs stations 4 to 6 after the gates and prints the difference from the last round.
- The Gazebo figure test of station 1 ([[projects/drone/problems/S2-the-classifier-reads-the-gazebo-figure-differently|S2]]).

## Exit

One full pass of the loop on the next data version the owner agrees, with each station's wall time recorded and its failures entered.
