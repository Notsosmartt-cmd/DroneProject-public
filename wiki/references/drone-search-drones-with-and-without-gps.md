---
title: >-
  How search drones work, with and without GPS: sensors, search patterns, and mapping while searching (background, not sourced)
category: references
tags: [drone, search-and-rescue, gps-denied, slam, thermal, coverage, hide-and-seek, background]
sources:
  - conversation:2026-12-10
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  A plain account of how typical search-and-rescue drones fly, sense, detect and report a find, and what changes when GPS is unavailable (onboard position from camera or lidar, a map built while searching, finds reported in map coordinates). Written from background knowledge with no fetched sources; the claims to check are listed at the end.
provenance:
  extracted: 0.15
  inferred: 0.75
  ambiguous: 0.1
base_confidence: 0.4
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# How search drones work, with and without GPS

> Written 2026-12-10 from the owner's two questions ("how do typical search drones work", "what about GPS-free search drones"). **No page was fetched for this one.** It is general background knowledge, and the product examples are from memory. The parts that come from fetched research are linked: [[references/drone-gps-free-sensing-explained]], [[references/drone-forest-simulation-and-gps]], [[references/drone-purdue-forest-tracking-demo]], [[references/drone-vt-purdue-research-2026]]. Hub: [[projects/drone/drone-project-overview]].

## Typical search drone (GPS available)

The loop: plan an area, fly a coverage pattern, sense, detect, work out where the target is, tell the ground team, then confirm up close.

- **Airframe.** Most search-and-rescue drones are enterprise quadcopters: roughly 30 to 50 minutes in the air, able to hover over a find, no runway needed. Fixed-wing or VTOL aircraft fly an hour or more and cover far more ground but cannot hover. (Typical figures, from memory.)
- **Sensors.** A zoom camera for daylight and detail; a thermal camera (an uncooled heat-sensing array, 640 by 512 pixels being typical on better units) that picks out body heat at night; a laser rangefinder to measure the distance to a spotted target; often a spotlight, a loudspeaker and sometimes a payload drop.
- **Flight pattern.** Parallel tracks (a "lawnmower" or creeping-line pattern), an expanding square or a sector sweep. Track spacing comes from how far off-track the sensor reliably sees. Altitude is a trade: higher gives a wider strip but a person is only a few pixels. The autopilot flies the waypoints using GPS.
- **Where to look first.** Teams weight areas by likelihood (last known point, typical lost-person behaviour) and cover the high-probability cells first, then repeat passes, because one pass seldom finds everyone.
- **Detection.** Usually a person watching live visible and thermal video; software person-detectors that flag candidates are becoming common. False alarms: warm rocks, animals, sun-heated ground.
- **Locating a find.** The drone's GPS position, the camera's pan and tilt angles, and either terrain height or the laser range give the target's coordinates, sent to ground teams as map pins, with live video relayed.
- **Limits.** Thermal does not see through foliage; it sees the canopy, and cold, leafless conditions work best. Wind, battery, radio line of sight, and the need for a pilot and an observer also limit it.

## Without GPS

GPS-free search matters where satellites fail: dense canopy, indoors, collapsed buildings, caves, mines, tunnels, or where the signal is jammed or spoofed. The search loop is the same; the drone also has to work out where it is and where it has already looked.

| Method | What it gives | Limit |
|---|---|---|
| Camera plus IMU (visual-inertial odometry) | position by tracking features between frames and blending with inertial data | needs light and texture; drifts slowly |
| Lidar plus IMU (lidar-inertial odometry) | position and a map, in the dark and in featureless spaces | heavier; dust and glass confuse it |
| Optical flow plus a downward rangefinder | velocity and height hold only, no position | the fallback many small drones use when GPS drops |
| Magnetic-field matching; camera against a satellite image | an absolute fix without a transmitter | company claim with no figures; metre-scale in simulation. See [[references/drone-vt-navigation-and-detection-projects]] |

- **Map while searching.** Mapping software builds the map in flight, and "frontier" exploration picks the next unexplored edge. The map also records what has been covered so the drone does not repeat itself. There are no pre-planned lawnmower lines in an unknown building.
- **Obstacle avoidance matters more.** These places are cluttered, so the drone needs onboard sensing and a planner that reacts at speed (the Purdue video's overlays name one, [[references/drone-purdue-forest-tracking-demo]]). A different answer is to take the hits: Flyability's Elios 3 pairs a protective cage with a lidar for mines and confined spaces.
- **Detection is unchanged:** thermal, visible light and person-detection software. Darkness, dust and smoke add problems, so these drones usually carry lights.
- **A find is reported in map coordinates**, relative to the launch point rather than latitude and longitude, as a pin on a shared map or in live video. Drift grows with distance flown unless the map lets the drone correct itself.
- **Radio is often lost too.** Tunnels and concrete block signals, so the drone must run on its own and retrace its path home. DARPA's Subterranean Challenge (ended 2021) drove much of this work.

## Staying inside the search area without GPS (background, 2026-12-10)

A drone without GPS keeps itself in bounds the same way it navigates: everything is in its own map frame, so the boundary must be too. The usual layers:

1. **A boundary in the map frame.** The search area is drawn relative to the launch point (or in the prior map's coordinates), and the onboard estimate is checked against it like a GPS fence. Because the estimate drifts, the margin is widened with distance flown (for example by the expected drift, a percent or two of the path) rather than kept fixed.
2. **The space bounds itself.** Indoors, in tunnels and in mines the walls are the boundary, and frontier exploration is limited to a set box or volume: the planner simply never picks a goal outside it.
3. **Fixes that cancel drift.** Returning to places already seen (loop closure), markers placed at the edge (printed tags the camera recognises), matching against a map made earlier or a satellite image, radio beacons set round the area (ultra-wideband ranging), or the range to the ground station's radio.
4. **Limits that need no position at all.** A maximum time or distance from home, a battery reserve that forces the trip back, a height ceiling from the barometer, or a physical tether.
5. **Fail-safes on estimate quality.** When the estimator's uncertainty grows past a limit, or tracking is lost, the drone hovers, lands, or retraces its path home; with a pilot watching, it hands back control.

**In PX4 specifically (from the source checked for this project):** the geofence works on the estimated global position, and with vision position and a set origin PX4 has one even with no GPS, so the fence then drifts with the estimate. The alternative this project looked at uses raw GPS for the fence only (`GF_SOURCE` 1) while the camera estimate flies the drone: [[references/drone-gps-for-boundary-only]].

## Examples named, from memory (check before use)

Skydio drones navigate on cameras; Flyability Elios 3 (cage plus lidar); the DARPA Subterranean Challenge; the FAST-LIO and SUPER software from the University of Hong Kong named in the Purdue forest video (that part is sourced on its own page).

## What applies to this build

The search checkpoint in `docs/STAGED_PLAN.md` uses GPS only roughly in the forest and leaves the camera to find the person and the trunks; the planned search route is a few look-round points with a full turn at each. The lidar route others use under trees is out because this build adds no sensors, so the open question is whether a camera-only method carries it. GPS error under trees is on [[references/drone-forest-simulation-and-gps]].

## To check before relying on this page

- The typical flight times, thermal resolution and fixed-wing endurance above.
- The product examples (Skydio, Elios 3) and the DARPA challenge's end date.
- That frontier exploration and loop-closure drift correction are used as described by current search-and-rescue drones, not only in research systems.
- Standard search patterns and probability-of-detection practice from a search-and-rescue manual, with a source.

## History

- 2026-12-10: page made on the owner's request to log both explanations.
