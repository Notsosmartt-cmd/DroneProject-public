---
title: >-
  QAV250 bench log
category: journal
tags: [drone, hardware, testing, qav250]
sources:
  - conversation:2026-11-21
created: 2026-11-21T00:00:00Z
updated: 2026-11-21T00:00:00Z
summary: >-
  Dated record of checks and measurements on the used Lumenier QAV250: what arrived, multimeter results, battery voltage, and what each result means for the next step.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.75
lifecycle: draft
lifecycle_changed: 2026-11-21
---

# QAV250 bench log

Running record of hands-on checks on the used Lumenier QAV250 (eBay). Add a dated section for each session. Hub: [[projects/drone/drone-project-overview]]. Readings are the owner's; interpretations are marked where they are inferred.

## 2026-11-21: arrival and first multimeter checks

### What arrived (from the owner's photos)
- The frame, props off. Lumenier QAV250 PDB v1.1 (the white bottom plate, "© 2014 Lumenier").
- Four ESCs visible through the PDB windows, each with a white "13/15" sticker on its main chip. No amp rating visible.
- Motor labels legible on three of four: Lumenier FX2206 (the listing photo showed "FX2206-13 2000KV").
- Flight board: the owner's identification is an AbuseMark Naze32 Full; the listing photos show "rev5" on it. ESC signal leads plug onto its pin header.
- XT60 battery lead: the plug's housing is yellowed (likely age); pins not yet inspected.
- A loose red and black pair, 24 AWG (printed on the black wire), runs from the PDB with bare ends; the red end is frayed.
- Arm wiring: motor leads joined to yellow, red and black extensions under heat shrink and held with zip ties.

### Multimeter checks (no battery connected)
Meter: Klein MM300, dial on the diode/continuity position (reads voltage drop; beep and about 0 = direct connection; OL = open).

| Probes | Reading | Meaning |
|---|---|---|
| Probe tips together | 0.00, beep | Meter works |
| Quad XT60 + to − | 1.715, no beep | No short across the battery lead |
| Loose red to loose black | about 1.6-1.7, no beep | No short between the loose wires |
| XT60 + to a frame screw | OL | Battery + does not touch the frame |
| Loose red to XT60 + | 0, beep | **The loose red wire is battery + directly** |
| Loose red (red probe) to the rear of the XT60 (black probe) | about 1.7, no beep | Consistent with a reading across the battery rails |
| XT60 − (red probe) to loose black (black probe) | about 1.7, no beep | The loose black wire is not a direct ground; something sits between them. Inferred: a switched output, possibly the PDB's "LEDs" output seen in the listing photos |

### Battery
- Tattu 3S 1800 mAh 45C, multimeter on DC volts, 20 V range: **11.53 V**, about 3.84 V per cell. That is storage charge, not full (full is 12.6 V, 4.20 V per cell).

### Outcomes
- Passed: no short on the battery lead; battery + isolated from the frame; the battery is healthy at storage level.
- Hazard: the loose red wire carries full battery voltage whenever a pack is plugged in, on thin unfused wire with a bare, frayed end. Insulate each end separately before any battery is connected; the build does not use this lead.
- Before flying: full charge in the M4's charge or balance mode, not storage mode.

### Not yet done
- Insulating the loose wire ends (not recorded as done).
- Inspecting the XT60 pins.
- USB connection to the Naze32 (firmware, sensors).
- First battery power-up with props off, through a smoke stopper: ESC start-up tones, heat check, 5 V check on the Naze32.
- ESC calibration and per-motor spin test from the setup app.

## Related
- [[projects/drone/drone-project-overview]]
- [[synthesis/drone-qav250-verified-build-2026-11]]
- [[concepts/drone-electronics-explained]]
