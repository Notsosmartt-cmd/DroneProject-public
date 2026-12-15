from pymavlink.dialects.v20 import common as mav
from pathlib import Path
from collections import Counter
p=Path('/mnt/c/Users/you/Documents/QGroundControl/Telemetry/2026-12-12 12-37-52.tlog');a=mav.MAVLink(None);a.robust_parsing=True
sample={};systems=Counter()
with p.open('rb') as f:
 f.seek(max(0,p.stat().st_size-3_000_000))
 while b:=f.read(65536):
  for m in a.parse_buffer(b) or []:
   if m.get_type() not in ('BAD_DATA',):systems[(m.get_srcSystem(),m.get_srcComponent())]+=1
   if m.get_type() in ('HEARTBEAT','AUTOPILOT_VERSION','GPS_RAW_INT','SYS_STATUS','RC_CHANNELS','STATUSTEXT','BATTERY_STATUS'):sample[(m.get_srcSystem(),m.get_srcComponent(),m.get_type())]=m.to_dict()
print('sources',systems)
for (sys,comp,kind),d in sample.items():
 if kind=='GPS_RAW_INT': print(sys,comp,kind,{k:d[k] for k in ['fix_type','satellites_visible','eph','epv']})
 elif kind in ('HEARTBEAT','SYS_STATUS','STATUSTEXT','AUTOPILOT_VERSION'):print(sys,comp,kind,d)
