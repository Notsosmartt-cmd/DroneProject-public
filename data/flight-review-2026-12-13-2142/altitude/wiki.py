from datetime import datetime,timezone
from pathlib import Path
root=Path('../../../wiki/projects/drone')
now=datetime.now(timezone.utc)
utc=now.strftime('%Y-%m-%dT%H:%M:%SZ')
local=now.astimezone().isoformat(timespec='seconds')
def page(n):return next((root/'findings').glob('finding-'+str(n)+'-*.md'))
def save(path,text):
 import re
 path.write_text(re.sub('(?m)^updated: .*','updated: '+utc,text),encoding='utf-8')
def record(n,src,text):
 p=page(n)
 header=p.read_text(encoding='utf-8').split('## What was found')[0].replace('  - "conversation"','  - "data/flight-review-2026-12-13-2142/altitude/'+src+'"')
 save(p,header+'## What was found\n\n'+text+'\n\nRecorded '+local+'. No real aircraft writes.\n')
record(184,'diagnostics.txt',"""In [[projects/drone/findings/finding-182-thirdmanualflight-shows-a-throttle-reduction-before|Flight 13]], both EKFs set starting_gps_fusion and reset_hgt_to_gps (+3.70 and +3.78 s). Local down reset counter advanced at +3.74 s, after the +3.50 s impact. Reference altitude went from unavailable to +2.859 m and delta_z was −2.859 m. Adjacent z readings were −0.477 and −0.383 m, a 9 cm difference. No 2.86 m physical jump or barometer failure was observed. PX4 position control has reset handling.

All ten logs 8–17 had zero recorded barometer errors and no baro fault flag. Only 13 had a local z reset. Barometer calibration count changed 1 to 2 between 13 and 14, offset −576.17 to +1501.46 Pa, indicated altitude about −167 to +4 m. SENS_BAR_AUTOCAL was on. PX4 can save an offset on the ground after GNSS height fusion stabilizes. This is consistent with the change but the exact write was between logs. Pressure-derived altitude varied up to 4.59 m within a run, including motion and handling. Do not treat this span as altitude accuracy.

## Record

Power filter replay on the logged samples (~5 Hz) used alpha = dt/(tau+dt) per recording. Out of 18 readings above 12.7575 V, 13 remained with 0.05 s, 7 with 0.10 s and zero with 0.20 s. At 0.20 s the largest filtered-minus-recorded dip was 0.57 V. Faster ADC samples are missing. No proof of cell overcharge or proof of harmless noise. Do not raise limits or change the divider based on this replay.

See data/flight-review-2026-12-13-2142/altitude/ power.csv, pressure.csv, gps-event.txt, diagnostics.py and review.png. Firmware 935addf1d6, VehicleAirData.cpp, gnss_height_control.cpp, MulticopterPositionControl.cpp, analog_battery.cpp and AlphaFilter.hpp. [PX4 battery calibration](https://docs.px4.io/main/en/config/battery).

## Leads to

Keep current sensor calibration. Check voltage once against simultaneous independent pack voltage. If steady readings agree, investigate the loaded power path and transients before filtering. Use a stationary ground log through GNSS acquisition to verify stable height and reference changes. See [[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|Altitude simulation]].""")
record(185,'altitude.csv',"""Created sim/gazebo/variants/qav250_flight13/qav250/model.sdf without changing the default. Nominal mass ~730 g from the archived component budget in docs/archive/UNDER_600_BUILD.md. Its line items total 682 g with a 122 g pack. Replacing that with a [156 g Tattu](https://equipmentcity.net/catalog/TA-45C-1800-3S1P-XT60) gives 716 g before uncertainty in camera and fittings. The previous full build estimate was 730 g. No scale or measured thrust. Video and acceleration constrain force per mass, not either separately.

## Record

16 Gazebo runs in data/flight-review-2026-12-13-2142/altitude/. See scores.txt, hashes.txt, README.md, altitude.csv and review.png. Each replay used its recorded controls and flight tuning, including vertical allocator for log 11 and tilted allocator for 13. Both models have real-world assumed 10° forward rotor geometry.

| Effective coefficient vs original | Log 11 first peak climb m/s | Log 13 first peak climb m/s |
|---|---:|---:|
| Recorded | 0.68 | 0.74 |
| 1.20 | 0.62 | 0.012 |
| 1.30 | 1.59 | 0.15 |
| 1.48 | 2.72 | 0.70 |

The 1.48 profile reached 0.30 m vs ~0.36 m estimated on log 13. It failed cross-validation on log 11. Treat as an experimental profile. Changing mass alone cannot justify the difference. Verify motor response, contact and pitch with independent data.

Two short Altitude trials barely rose and did not acquire GPS while armed. Eight longer trials compared two height references and a synthetic pitch offset twice each. During late GPS acquisition four GPS-reference runs had an armed z reset, four baro-reference runs had none. No real offset injection. At 4.5 s with centered pitch, simulated displacement 3.18–3.31 m fell to 0.85–0.88 m with pitch offset. By 6 s even the offset cases drifted 1.77–1.80 m. These are simulator values only.

## Leads to

Altitude mode cannot hold XY. Keep board level, no permanent RC trim. Do not attempt a confined hover. Validate independent position and height before automated flight. [[projects/drone/findings/finding-184-gps-height-reset-and-voltage-filter|Sensor audit]].""")
p=page(182);save(p,p.read_text(encoding='utf-8').replace('Log 13 local down reset −2.86 m at +3.74 s after first impact.','Log 13 reported delta_z −2.86 m when GPS established the reference. Adjacent z samples differed by only 9 cm. See [[projects/drone/findings/finding-184-gps-height-reset-and-voltage-filter|reset audit]].'))
p=root/'plan/second-flight-checks.md'
s=p.read_text(encoding='utf-8').replace('**2026-12-13 18:59 EST current status:**','''## After ThirdManualFlight

'''+local+''' — [[projects/drone/findings/finding-184-gps-height-reset-and-voltage-filter|Sensor audit]] and [[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|Altitude tests]] supersede the earlier readiness summary.

- [x] Trace Flight 13 reset, replay voltage filtering and compare the model across logs 11 and 13.
- [ ] Verify steady power-module voltage once using a simultaneous independent reference. Resolve recurring spikes. No more charger photos needed.
- [ ] Verify stationary height through GPS acquisition, then verify stable height and control with clearance for forward movement. Avoid a confined Altitude-mode attempt. The simulator did not establish safe clearance.
- [ ] Resolve residual yaw and verify horizontal positioning before one-button hover. No additional RC, level or ESC calibration indicated by this audit.

**2026-12-13 18:59 EST historical status**''')
save(p,s)
