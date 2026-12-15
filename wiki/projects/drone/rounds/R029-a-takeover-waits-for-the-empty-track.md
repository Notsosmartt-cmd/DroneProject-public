---
title: >-
  R029: A takeover waits for the empty track
category: projects
tags: [drone, round, logic]
node: round
id: R029
seq: 29
kind: logic
status: done
when: 2026-12-11 05:05-05:43
call: rejected (takeover_min_empty_s stays off); L13 waits for the data (C22)
prev: "[[projects/drone/rounds/R028-doubt-on-regaining-a-track-after-a]]"
next: "[[projects/drone/rounds/R030-target-answers-capped-after-a-doubt]]"
sources:
  - "conversation"
created: 2026-12-11T10:05:35Z
updated: 2026-12-11T10:45:16Z
summary: >-
  A takeover waits for the empty track
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# R029: A takeover waits for the empty track

## What changes and why

Problem L13 (round R028): the print look-alike, misread as the target for a second at close range, took the lock the moment the wearer was hidden behind it for one frame. New lock option `takeover_min_empty_s`: the locked track must have had no box for that long before another track may replace it. Here 0.5 s.

## How it is judged

Two print look-alike sets (`gt5_print_wait`, `gt5_print_wait2`, 10 runs) against R027b and R028 (2 of 10 runs with a wrong follow over 1 s): no wrong follow over 1 s. The ordinary hover set (`gt5_wait`) against R025b and R028 (5 of 5): walk-ins re-found as before (gaps re-seen within 3 s).

## What ran

Round `r029`, 05:05-05:43.

## Results

| set | result | wrong follows over 1 s |
|---|---|---|
| print look-alike, with the wait | 3 of 5 | 8.8 s and 2.3 s, both in the first 10 s |
| print look-alike again | 4 of 5 | 7.3 s in the first 13 s |
| hover, with the wait | 5 of 5 (53 of 55 crossings, 57 of 57 gaps re-found) | none |

Against R027b and R028 (2 of 10 print look-alike runs with a wrong follow): 3 of 10, no better. One wrong run read frame by frame (`run_20261211_051832`): at 4.2 s the wearer and the look-alike overlapped at the picture's left edge and the tracker gave the wearer's box to the look-alike's track number (so the takeover at 5.1 s went to the right person); at 10.6 s, at their next crossing, the track slid back onto the look-alike; the crossing doubt set it to -3, but the classifiers answered "target" on the look-alike on some frames (up to 0.97) between the "not target" ones, so the evidence hovered at -0.1 to -3 and took 7 s to reach the drop at -6.

## Call

Rejected: the takeover was not the fault in these runs, and the wait changed nothing. What lets the print look-alike hold a wrong lock is the classifiers answering "target" on it at close range (problem C22, the next data version) together with the tracker swapping two people who overlap at the picture's edge. L13 waits for the data; a lock-side option (a faster drop after a crossing doubt) is noted on its page.

## Problems touched

## Outputs
