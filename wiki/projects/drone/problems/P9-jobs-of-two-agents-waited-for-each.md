---
title: >-
  P9: Jobs of two agents waited for each other on a PC that had room
category: projects
tags: [drone, problem, records]
node: problem
id: P9
area: records
status: done
track: software
found_in: R042
sources:
  - "conversation"
created: 2026-12-19T04:56:07Z
updated: 2026-12-19T13:43:49Z
summary: >-
  Two lanes of one job each made two sessions queue for hours; tools/heavy_guard.py now shares threads, memory and the NVIDIA card job by job, keeps notes between agents, and the rules are in wiki/AGENTS.md
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# P9: Jobs of two agents waited for each other on a PC that had room

## Problem and evidence

On the evening of 2026-12-18 two sessions had about 100 simulated flights, a training and several replays to run. They went through two lanes of one job each (`tools/heavy_guard.py`, the owner's decision of 2026-12-10).

- A lane was held whatever the job used: for over an hour by a scoring that did not touch the card (P8), and by a whole set of flights one after another, at about 40% of the PC.
- A lane said nothing about the processor, which is the limit: a training in one lane and four flights in the other cut the flights from 15.0 to 12.0 pictures a second.
- The sessions built the same thing twice within minutes (S34 and S35), measured at the same moment and spoiled each other's numbers (23:32 to 23:35), and worked for up to 15 minutes on messages the other had not read yet, because a busy session reads them only between steps.

The owner, 2026-12-18, about 23:50: let the simulations use the NVIDIA card so that both agents can fly at once; record it, so that later sessions coordinate and run side by side instead of waiting; let agents talk to each other; share the PC so that fewer tasks wait.

## Fix

1. **Shares in place of lanes:** a job says its kind; `tools/pc_resources.json` says what a kind needs (threads, memory, the card's memory) and what the PC has, each number with its source. It starts when it fits beside what runs; the PC's real load counts too. A lower limit on threads holds while anything flies. A waiting job can be overtaken for 20 minutes, then it goes first. `--alone` for measurements. The old `--lane` calls work unchanged and are seen by both.
2. **Each flight a share of its own,** in a slot (S34), so that the sets of two sessions fill the PC together.
3. **Notes between agents:** `heavy_guard.py say` and `board`, shown by `status`, beside messages from session to session.
4. **The person finder of the simulator on the NVIDIA card** (S34, built by the session that flies the take-offs). On the drone it runs on the camera's chip, so the processor had no reason to carry it here.
5. **The rules:** `wiki/AGENTS.md`, "Sharing this PC"; a short form in the working rules.

## Test and pass mark

`python -I tools/heavy_guard.py test` (side by side, one at a time in a lane, the flight limit, memory promised to a job that has just started, overtaking, a killed job cleared away with all it started). In use: flights of two sessions in the air at the same time, all steady, with neither waiting for the other's set to end.

## History

- 2026-12-18, 23:55: the guard rebuilt and tested; it read the set then flying under the old one. In use by two sessions: not yet.
- 2026-12-19, 00:18: in use by two sessions: two flights of each in the air at once, 14.9 pictures a second. The flights' session had moved its runner to a share for each flight. Its ten queued flights would have kept the other out for a while, so whoever has fewer jobs running now goes first, then who asked first.
- 2026-12-19, 02:00 to 02:08: a training (4 data workers, the NVIDIA card shared with the person finder) beside three flights through the guard: none disturbed.
- 2026-12-19: proved: from 00:15 to 03:25 two sessions flew through it at the same time, up to four flights at once, and for some minutes a training beside them; no set waited for another's to end. Of this session's 150 flights and runs one part was disturbed and flown again.
