import time,json,pathlib
from pymavlink import mavutil as m
c=m.mavserial('COM3',115200,source_system=255,source_component=190);h=c.wait_heartbeat(timeout=8);assert h and h.autopilot==12
out={}
for name in ('BAT1_V_FILT','EKF2_HGT_REF'):
 for attempt in range(4):
  c.mav.param_request_read_send(h.get_srcSystem(),h.get_srcComponent(),name.encode(),-1)
  end=time.monotonic()+3
  while time.monotonic()<end:
   x=c.recv_match(type='PARAM_VALUE',blocking=True,timeout=1)
   if x and x.param_id==name:out[name]=x.param_value;break
  if name in out:break
print(out)
pathlib.Path('data/pixhawk-altitude-2026-12-13/post-reboot-read.json').write_text(json.dumps(out,indent=2));assert abs(out['BAT1_V_FILT']-.2)<1e-5 and out['EKF2_HGT_REF']==0
c.close()
