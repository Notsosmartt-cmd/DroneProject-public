---
title: >-
  Finding 251: In the simulated follow the new torso classifier confirms the wearer from behind 99% of the time, and changes nothing about the look-alike
category: projects
tags: [drone, finding, audit]
node: finding
id: 251
number: 251
status: recorded
sources:
  - "conversation"
created: 2026-12-19T06:51:05Z
updated: 2026-12-19T06:51:05Z
summary: >-
  Round R042: 12 of 12 straight-line follows for both new pairs as for today's, the wearer from behind called target 99 and 100% of the time against 43%, and 5 and 6 of 15 look-alike runs with a wrong follow against 4, a miss of the mark that chance explains
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 251: In the simulated follow the new torso classifier confirms the wearer from behind 99% of the time, and changes nothing about the look-alike

## What was found

Round [[projects/drone/rounds/R042-the-new-torso-classifier-in-the-simulated|R042]]: the torso classifier trained again ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]) with today's main shirt classifier and with version 3.7's run 3, against today's pair. Simulation only; 78 flights and runs, marks written before the first.

| Test | Today's pair (control) | Today's main + new torso | 3.7 run 3 + new torso | Mark |
|---|---|---|---|---|
| Straight-line follow, good flights | 12 of 12 | 12 of 12 | 12 of 12 | **met by both** |
| in range (median flight; least) | 87%; 69% | 85%; 74% | 89%; 80% | |
| with the other person; nearest | 0; 1.61 m | 0; 1.58 m | 0; 1.66 m | |
| Close follow, three runs of 100 s | all last, no wrong stretch | the same | the same | **met by both** |
| from behind, called "target" | 43% | **99%** | **100%** | |
| from behind, "can't tell" | 56% | 0% | 0% | |
| Look-alike in another print, runs with over 1 s on it | 4 of 15 | 5 of 15 | 6 of 15 | **missed by both**, by one and by two runs |
| all time on somebody else | 33 s | 49 s | 20 s | |

1. **The close back view is settled.** Today's pair cannot tell on more than half of the pictures from 2.5 m behind and lives on the lock's memory; with the new torso classifier nearly every picture confirms the wearer. All three kept the lock all the time in these runs, so the gain is margin, not flights saved.
2. **The look-alike is as bad as before, with any pair.** One run in three, as in rounds R027 to R030 (10 of 30). 4, 5 and 6 of 15 cannot be told apart (chance of such a difference between equal pairs: 1.0 and 0.7). The mark asked for no more runs than the control, so it is missed.
3. **The new torso classifier is not the cause.** The look-alike is called "target" on 17.5% of its pictures with it and 17.9% with today's: those answers come from today's main classifier. Version 3.7's run 3 calls it "target" on 7.6%, and its wrong follows are shorter (longest 11 s against 16 s), but not fewer: while the lock sat on the look-alike it answered "not target" 93% of the time, so there the lock was passed to the wrong person, as [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]] describes, and had to drain.

## What this does not show

- The simulator's shirt is half as bright and more saturated than the real one (S30), and its look-alike wears a print made to be confused.
- The real camera: on the real photos the new torso classifier finds the wearer 3 points less often (accepted by the owner, 2026-12-18).
- Anything on the Pi. The torso model has the same size as today's, so its time should be the same; not measured.

## Record

- 2026-12-18 23:17 to 2026-12-19 01:48, up to four flights at once ([[projects/drone/problems/S34-only-one-simulated-flight-runs-at-a|S34]]); every part steady by its picture times, one look-alike set disturbed and flown again. Control of the straight line: `line14s`.
- `python -I tools/audit/pair_flights.py score`: `tools/audit/results/2026-12-19/pair_flights.txt`; `tools/audit/lookalike_answers.py`: `lookalike_answers.txt` beside it. Flights: `sim/flights/pairs/`, `sim/flights/takeoff/pair_torso2`, `pair_q3` (git-ignored).

## Leads to

- The owner's word: today's main classifier with the new torso classifier for the drone, though the look-alike mark is missed. Nothing is on the drone.
- [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]]: the pass of the lock to the wrong person, not the classifiers alone. [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]]: the look-alike in the next version's stills.
