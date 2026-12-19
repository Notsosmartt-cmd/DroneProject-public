---
title: >-
  C29: The plain stills never show the wearer from behind, and call look-alikes from behind not target three times as often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C29
area: data-candidate
taken_into: "3.7"
verdict_for: "3.7"
status: done
track: software
blocked_by: ""
sources:
  - "conversation"
created: 2026-12-17T06:41:48Z
updated: 2026-12-19T13:43:47Z
summary: >-
  The plain stills never show the wearer from behind, and call look-alikes from behind not target three times as often
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# C29: The plain stills never show the wearer from behind, and call look-alikes from behind not target three times as often

**Status:** in data version 3.7 (2026-12-18): kept: its plain stills are the one change with a clear gain on the real photos, +6.2 (2 to 11) ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).

## Candidate

In the next version the plain stills show the wearer from every side, about a third from behind as in version 3.2, and one rule labels a back view for the wearer and for a look-alike alike: firm only with 30 px of what tells them apart in view, "can't tell" otherwise.

## Evidence

Version 3.6's plain stills: the wearer from behind 0 of 440 (version 3.2: 279 of 803); look-alikes from behind labelled "not target" 28 to 46% (11 to 15%). Back-view labels moved the real score by 6 to 16 points in versions 3.5 and 3.6's pilot ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]).

## Tested so far

Nothing for this candidate itself. [[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]] tests the label half of it on the stills there are.

## History

- 2026-12-17: entered from [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]].
- 2026-12-17: row 1 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
- 2026-12-17, 09:52: training test T6 ([[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]): version 3.6's back stills added to its plain stills win back +5.0 on the real photos (1 to 9, averaged models; single runs 0.0); labelling look-alikes from behind "can't tell" +2.8, not proven. Supports this candidate; it stays a candidate for data version 3.7 row 1.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 1.
- 2026-12-19, verdict for version 3.7: **done, kept:** its plain stills are the one kind with a clear gain on the real photos, +6.2 (2 to 11); plain stills are made this way from now on ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).
