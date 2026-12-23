---
title: >-
  C28: Other people in the stills wear blue far more often and dark far less often than real people
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C28
area: data-candidate
taken_into: "3.7"
verdict_for: "3.7"
status: waiting
track: software
blocked_by: "D1"
sources:
  - "conversation"
created: 2026-12-17T06:18:20Z
updated: 2026-12-19T13:44:10Z
summary: >-
  Other people in the stills wear blue far more often and dark far less often than real people
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# C28: Other people in the stills wear blue far more often and dark far less often than real people

**Status:** in data version 3.7 (2026-12-18): its marks missed: dark-topped real strangers let in 2.1% (1.4% wanted), blue-topped 4.3% against 2.5%; prints on strangers became rarer ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]], C30).

## Candidate

In the next version: the look-alikes kept in number, and plain strangers added round them, half of them in dark tops, until blue is under a quarter. No look-alike is taken out.

## Evidence

A blue top: 42% of the other people in version 3.6's training crops (30% in version 3.2), 3% of the 3,739 real ones. A dark top: 18% (22%), 44% of the real ones. With version 3.6 the model lets in fewer blue-topped strangers and more dark-topped ones ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]).

## Tested so far

Nothing trained or rendered for it. The test, when a version takes it up: wrong accepts on the real crops by colour of top, at the same strictness: dark tops no worse than version 3.2's 1.4%, blue no worse than 3.6's.

## History

- 2026-12-17: entered from [[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]].
- 2026-12-17: row 4 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
- 2026-12-17, 09:52: training test T6 ([[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]): with version 3.6's plain stills 6.4% of real strangers score over the cut-off (0.9% without); leaving out 124 of the 495 look-alike strangers lowers that to 3.6% (averaged) but the wearer is not found more (+0.2). Strangers have to change in kind (real clothing), not only in number; it stays a candidate for data version 3.7 row 4.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 4.
- 2026-12-19, verdict for version 3.7: **kept for the next version, in another shape:** dark tops 2.1% let in (1.4 wanted), blue 4.3% against 2.5; the plain tops made prints on strangers rarer, which became C30 ([[projects/drone/findings/finding-243-the-nodes-older-torso-model-causes|finding 243]]). Next: [[projects/drone/plan/data-version-next|the next version, proposed]].
- 2026-12-21: in flights 44 and 45 the second person wore black; others scored over 0.5 in 14% of their pictures ([[projects/drone/findings/finding-290-what-the-six-real-follows-measure|finding 290]]).
