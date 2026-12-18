---
title: >-
  D16: What in version 3.6's plain stills lowers the real-photo score is not isolated
category: projects
tags: [drone, problem, data]
node: problem
id: D16
area: data
status: done
track: software
blocked_by: ""
sources:
  - "conversation"
created: 2026-12-17T06:41:48Z
updated: 2026-12-18T08:04:56Z
summary: >-
  What in version 3.6's plain stills lowers the real-photo score is not isolated
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# D16: What in version 3.6's plain stills lowers the real-photo score is not isolated

**Status:** answered with data version 3.7, approved 2026-12-18.

## Problem and evidence

Added to version 3.2's stills, version 3.6's plain stills take the real-photo score from 65.2% to 60.8% (245 of them) and 57.6% (all 522), while the rendered score rises ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]). The contrast look, the tall shape and the hard cases are ruled out. Not tested: no wearer from behind in them, look-alikes from behind labelled "not target" three times as often, the blue-heavy strangers, the brightness range.

## Fix

No render. Recipes on the stills there are, each against `cls_p_core`, five runs, averaged too:

1. look-alikes seen from behind in the plain stills labelled "can't tell" (as most were in version 3.2);
2. the plain stills with the back stills, and the wearer's backs as labelled now;
3. the plain stills with only as many blue-topped strangers as version 3.2 has;
4. the plain stills' darker half and brighter half.

What brings the real score back names the cause; it then goes into the next version's generator or label rule.

## Test and pass mark

One recipe at least 5 points over `cls_p_core` on the real photos with the range clear of zero, and no loss on the fixed tests. None: the cause is in what a recipe cannot take out, and the next version starts its plain stills from version 3.2's generator settings, changing one thing at a time.

## History

- 2026-12-17: entered from [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]. Ready: needs the NVIDIA lane only.
- 2026-12-17: row A1 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
- 2026-12-17, 09:52: tested (training tests T6, [[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]). The loss is in real strangers scored as the wearer (6.4% over the cut-off against 0.9%). The back stills pass the mark on the averaged models (+5.0, 1 to 9; single runs 0.0); the brighter half (+3.9), the back-view labels (+2.8) and fewer blue strangers (+0.2) do not. Status stays open until the owner has seen it; the evaluation of found problems decides it.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); the cause it found is what rows 1 and 4 change.
