---
title: >-
  Finding 32: The label rule gives the same plain blue back two labels
category: projects
tags: [drone, finding, audit]
node: finding
id: 32
number: 32
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The label rule gives the same plain blue back two labels
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 32: The label rule gives the same plain blue back two labels

*Section of the audit: G. Label rule and real back views (added from 16:59 the same day).*

## What was found

**The label rule gives the same plain blue back two labels.** `prepare_v3.py` (`label_of`) calls the target "can't tell" when its print is too small to read, but calls anyone else "not target" whenever enough of the top is in view, without asking whether a print could have been read there. `docs/DATA_QUALITY_SPEC.md` point 8 lists "a plain back" under "can't tell" for every person. From behind the two show about the same thing: the print-bearing area in view is 451 px for the target and 464 px for the same cloth without print (medians at 128 px, training split), and the target's readable print is 29.1 px against the 30 the rule needs.

| Back views, training split | Target | Can't tell | Not target |
|---|---|---|---|
| The target | 77 | 196 | 0 |
| Same cloth, no print | 0 | 17 | 221 |
| Plain blue long sleeves | 0 | 14 | 144 |
| All three together (669 crops) | 12% | 34% | 55% |

So the training set teaches that a blue long-sleeve back with no lettering to read is "not target" more often than "can't tell". That is the answer the saved model gives for 26 of 69 real back views (finding 20), and the one that drops the lock under the node's capped rule (finding 4). On the rendered test split the model does tell the two apart by the faint lettering: target backs 20 target / 54 can't tell / 16 not target; same-cloth backs 1 / 11 / 67. Whether the rule causes the real-footage result was tested next (finding 33).

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 32 | Back views of blue long sleeves, training split (669 crops) | labelled target 12%, can't tell 34%, not target 55%; target backs 196 can't tell, same-cloth backs 221 not target, with 451 and 464 px of print-bearing area in view | 16:59:21 | `label_rule_backs.txt` | `docs/DATA_QUALITY_SPEC.md` point 8: a plain back is "can't tell"; `prepare_v3.py` (`label_of`) |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
