---
title: >-
  Virginia Tech Counter-UAS Testing and Research Center (opened 2026-08-28): what it tests, what it names, what it leaves out
category: references
tags: [drone, virginia-tech, counter-uas, detection, rf, research]
sources:
  - conversation:2026-12-09
  - https://news.vt.edu/articles/2026/08/nation-s-drone-defenses-bolstered-by-new-center.html
  - https://news.vt.edu/articles/2026/08/virginia-tech-new-research-center-drone-defense-army-infastructure0.html
  - https://wjla.com/news/local/virginia-tech-opens-new-facility-to-test-technology-designed-to-detect-stop-drones-august-2026
  - https://news.vt.edu/articles/2025/04/research-counteruascenter.html
  - https://www.defenseone.com/business/2025/05/killing-drones-softly/405588/
  - https://cardinalnews.org/2026/08/31/virginia-tech-gears-up-to-fight-enemy-drones/
created: 2026-12-09T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Virginia Tech opened a counter-drone test centre at Kentland Farm on 2026-08-28 with the US Army: an outdoor sensor range with a hilltop radar platform, an indoor signal-shielded lab and a virtual environment. Only one sensor is named (an Echodyne radar shown at the opening); the pages say nothing about GPS and report no test results.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.65
lifecycle: draft
lifecycle_changed: 2026-12-09
---

# Virginia Tech Counter-UAS Testing and Research Center

> Researched 2026-12-09 and 2026-12-10 from six pages, each read in full by a helper agent (table at the end). Everything here is the universities' and the press's own account; nothing was tested. Background only: this build follows one person in a blue shirt and does not design for detecting, stopping or intercepting aircraft. Overview: [[references/drone-vt-purdue-research-2026]]. How each sensor works in general: [[references/drone-gps-free-sensing-explained]].

## What it is

- A test and research site for **detecting, tracking and stopping drones**, at Virginia Tech's Kentland Farm, Blacksburg. The ribbon was cut on 2026-08-28.
- Three parts: an **outdoor range**, an **indoor lab** and a **virtual environment**.
- Run by the Virginia Tech National Security Institute (VTNSI) and the Mid-Atlantic Aviation Partnership (MAAP, one of nine FAA-designated UAS test sites), with the US Army as partner.
- The 2025 article called it the "Counter UAS Research and Testing Center" and said it would add to an existing centre; the 2026 pages reverse the words to "Testing and Research Center".

## Money and people

- **$5 million** from the Army's Combat Capabilities Development Command C5ISR Center, announced May 2025. Two pages (the 2025 standfirst and the WJLA story) say "Department of Defense" instead; the article bodies and Defense One say Army. No other amount appears.
- Tombo Jones (MAAP director) and Austin Phoenix (director, VTNSI Mission Systems Division) are the people quoted on what is tested. About 20 VTNSI students work on the virtual part and three MAAP students on the outdoor range (2025 article).
- WJLA says it was about three years in the making and that the Army gives weekly guidance on battlefield threats.

## What each part is said to do

| Part | What the pages say | Sensor or device named |
|---|---|---|
| Outdoor range | A network of sensors across the range records where each drone is and how the centre's sensors see it, to score counter-drone systems and algorithms (2026). A "high number of sensors" collects detailed data (2025). Synthetic drone emulators are used, and the range can generate signals that look like cars, Bluetooth devices and other urban clutter. | The sensor network's types are not named |
| Hilltop platform | A 20-foot platform on a hill, built to imitate a base's line of sight, where a radar will sit and detection and defeat systems will be tested (Cardinal News, 2026-08-31). Two telescope domes with monitoring equipment are also on site; what they do is not stated. | An Echodyne radar (the article spells it "Echoshield"), shown at the opening as a display unit |
| Indoor lab | Blocks outside signals so the telltale signals a drone gives off can be collected and commercial counter-drone systems tested under control (2025, 2026). Cardinal News: it tests whether a system can detect and recognise a drone's radio signal. | None |
| Virtual environment | Builds and tests autonomy, makes digital models of the other two sites and makes scenarios to replay on them. | None |
| Radio-frequency detection | Jones: many drones use Bluetooth or Wi-Fi, so a detector must find one among devices on the same bands. The 2026 article says drones can fly undetected by radio-frequency detectors. | Not tied to a product |
| Defense One's example (not a VT statement) | A radio-based product (D-FEND EnforceAir) that on a tripod, vehicle or backpack tracks and detects nearby drones out to 5 km and can take one over within about 2.5 km; shown at a Northern Virginia demonstration. The article does not say VT uses it. | D-FEND EnforceAir |

What is tested: commercial counter-drone systems, swarms (Jones: to find the point where a defence is overwhelmed), algorithms and sensors, non-kinetic defeat and drone-on-drone defeat. Test drones are off-the-shelf models, kit-built aircraft and custom or simulated advanced ones. WJLA says the goal is to evaluate detection and defeat technology, not to build drones.

## GPS

None of the five pages mentions GPS or flying without it. The one statement about position is that the sensor network keeps a precise record of where each drone is; the pages do not say where that position comes from. **Inference, not stated:** it is most likely the reference ("ground truth") the systems under test are scored against.

## What the pages do not say

- The types of the range's sensor network (camera, infrared, acoustic, radio receivers), models other than the one display radar, counts, ranges, bands, detection or tracking accuracy. Acoustic detection is not described for this centre; a separate student project that uses microphones is in [[references/drone-vt-navigation-and-detection-projects]].
- Any test result, or the name of any system tested at the centre.
- Swarm sizes, total project cost beyond the $5 million, facility size, or whether all three parts were working at the opening.
- Testing start: Defense One (May 2025) said January 2026; WJLA says the first students would use it in the Fall 2026 semester.

## What applies here

Nothing to build from. The one point that changes a choice is that **radio-based detection misses a drone that is not transmitting**, which is why the radar, camera and sound methods in [[references/drone-gps-free-sensing-explained]] exist. This build's drone is a transmitting MAVLink and video platform flown in sight of the pilot.

## Sources

| Page | Date | Read |
|---|---|---|
| Virginia Tech News, "Nation's drone defenses bolstered by new center" (`news.vt.edu/articles/2026/08/nation-s-drone-defenses-bolstered-by-new-center.html`) | 2026-08-28 | in full |
| Virginia Tech News, media advisory on the centre opening (`news.vt.edu/articles/2026/08/virginia-tech-new-research-center-drone-defense-army-infastructure0.html`) | 2026-08-19 | in full |
| WJLA, "Virginia Tech opens new facility to test technology designed to detect, stop drones" | 2026-08-28 | in full |
| Virginia Tech News, "New research center aims to elevate nation's drone defense" (`news.vt.edu/articles/2025/04/research-counteruascenter.html`) | 2025-05-21 | in full |
| Defense One, "Killing drones softly" | 2025-05-27 | in full |
| Cardinal News, "Virginia Tech gears up to fight enemy drones" (`cardinalnews.org/2026/08/31/virginia-tech-gears-up-to-fight-enemy-drones/`) | 2026-08-31 | in full, read twice by two helper agents |

## History

- 2026-12-09: page made from the research session that produced [[references/drone-vt-purdue-research-2026]].
- 2026-12-10: radar, hilltop platform and indoor-lab details added from the Cardinal News piece, which names the only sensor in this page.
