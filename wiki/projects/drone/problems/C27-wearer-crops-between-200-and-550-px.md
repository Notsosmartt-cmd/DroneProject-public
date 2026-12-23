---
title: >-
  C27: Wearer crops between 200 and 550 px are thin, where half the real ones are
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C27
area: data-candidate
status: dropped
track: software
blocked_by: ""
verdict_for: 3.7
sources:
  - "conversation"
created: 2026-12-17T06:18:20Z
updated: 2026-12-18T08:04:55Z
summary: >-
  Wearer crops between 200 and 550 px are thin, where half the real ones are
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# C27: Wearer crops between 200 and 550 px are thin, where half the real ones are

**Status:** dropped 2026-12-18 with the approval of data version 3.7.

## Candidate

In the next version: the core stills' camera places spread so that the wearer's size is even from 100 to 650 px, not in two heaps. Goes with [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]].

## Evidence

Half of the real wearer crops are 200 to 550 px tall (3.5 to 9 m from the drone); 17% of version 3.6's are and 26% of version 3.2's. The close job is at 630 px, the other jobs at 111 to 125 px ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]). At 150 to 400 px the new model finds 51% of the real wearer against 60%.

## Tested so far

Nothing trained or rendered for it. The test, when a version takes it up: `tools/audit/version_mix.py`: at least 35% of the firm target crops between 200 and 550 px; the fixed tests not worse.
- 2026-12-17, a test before any render (triage of the candidates; not run): a recipe on the stills there are (versions 3.2 and 3.6) that leaves out wearer crops under 100 px down to the real share (6% against 28%), so the 200 to 550 px ones weigh more; five runs, averaged, against `cls_p_all`. Pass: the real photos' middle size third (now 63%) up with the range clear of zero, the fixed tests no loss. If it passes, rendering the sizes (3.7 row 3) is worth its stills; if not, the sizes are not the cause.
- 2026-12-17, 14:37 to 15:16: **run, and it fails** ([[projects/drone/findings/finding-236-leaving-the-small-crops-out-of|finding 236]]): every crop of 100 px or less left out of training; the real middle size third 60% to 59%, the fixed tests −4.3 (−7 to −2) averaged. The sizes are not the cause; the candidate is proposed dropped from version 3.7.

## History

- 2026-12-17: entered from [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]].
- 2026-12-17: row 3 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-17, 15:16: the test before any render ran and failed (finding 236); proposed dropped, for the owner's review with version 3.7.
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this one is dropped: its test before any render failed (finding 236).
- 2026-12-21: real evidence from the six follows: the wearer's shirt score is under 0.5 in 49% of pictures at 150-250 px and 27% at 250-400 px, against 9% over 400 px ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]). To be weighed with the found problems.
