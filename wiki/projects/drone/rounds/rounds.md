---
generated_by: tools/wiki_nodes.py index
title: >-
  Rounds: the iteration loop's rounds in order
category: projects
tags: [drone, index]
node: index
id: rounds
sources:
  - "local: tools/wiki_nodes.py"
created: 2026-12-09T23:00:00Z
updated: 2026-12-10T06:57:59Z
summary: >-
  Index of the round pages, a linked list from the first round to the latest; the latest is where the work stands. Rebuilt by tools/wiki_nodes.py index.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Rounds

One page per round of [[projects/drone/plan/iteration-loop|the iteration loop]], in order; each page links the round before and after it. Start a round with `python -I tools/wiki_nodes.py new round "title" --kind logic|simulator|data|model|measure`. Rebuilt by `tools/wiki_nodes.py index`. Back to the [[projects/drone/drone-project-overview|project hub]].

**Latest:** [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] (done): The matched crop under the per-second lock rule

| Round | What | Kind | Status | Call |
|---|---|---|---|---|
| [[projects/drone/rounds/R001-gazebo-baseline-with-todays-models|R001]] | Gazebo baseline with today's models | measure | done | record kept; comparison replaced after R002 |
| [[projects/drone/rounds/R002-one-flight-profile-for-the-camera-the|R002]] | One flight profile for the camera, the heights and the follow distance | simulator | done | adopted |
| [[projects/drone/rounds/R003-follow-distances-from-9-m-to-2|R003]] | Follow distances from 9 m to 2 m, control only | measure | done | 6 m passes; 4 m nearly; 3 m and 2 m fail on the gap |
| [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]] | Close follow at 2.5 m behind and 2 m up: protect the gap | logic | done | adopted for the gap; distance band not met |
| [[projects/drone/rounds/R005-hold-the-distance-at-2-5-m-behind|R005]] | Hold the distance at 2.5 m behind: dead band, slow correction, short fit, feet offset | logic | done | rejected as a bundle; two causes found |
| [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|R006]] | Braking room and a later fade: second try at holding the distance | logic | done | adopted for holding the distance; the 1.3 m floor not reached |
| [[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting|R007]] | Height from the picture against a drifting height reading | logic | done | adopted: height held from the picture |
| [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]] | The node cuts the classifier's crop as training does | logic | done | adopted: back views no longer called not target |
| [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]] | The matched crop under the per-second lock rule | logic | done | kept as a candidate: 2 of 5 runs pass; one 4 s wrong follow |
