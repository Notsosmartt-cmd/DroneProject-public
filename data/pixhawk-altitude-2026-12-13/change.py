import time,json,pathlib
from pymavlink import mavutil as m
p=pathlib.Path('data/pixhawk-altitude-2026-12-13')
c=m.mavserial('COM3',115200,source_system=255,source_component=190)
h=c.wait_heartbeat(timeout=5);assert h and h.autopilot==12 and not h.base_mode&128
sys,comp=h.get_srcSystem(),h.get_srcComponent()
c.mav.param_request_list_send(sys,comp)
a={};end=time.monotonic()+45;count=None
while time.monotonic()<end:
 x=c.recv_match(type='PARAM_VALUE',blocking=True,timeout=2)
 if x:
  a[x.param_id]={'value':x.param_value,'type':x.param_type,'index':x.param_index};count=x.param_count
  if len(a)==count:break
assert len(a)==count and count>1000,(len(a),count)
(p/'before.json').write_text(json.dumps(a,indent=2))
for key,val in [('BAT1_V_FILT',.2),('EKF2_HGT_REF',0)]:
 c.mav.param_set_send(sys,comp,key.encode(),val,a[key]['type'])
 end=time.monotonic()+5
 while time.monotonic()<end:
  x=c.recv_match(type='PARAM_VALUE',blocking=True,timeout=1)
  if x and x.param_id==key and abs(x.param_value-val)<1e-5:print('verified',key,x.param_value,flush=True);break
 else:raise RuntimeError('unverified '+key)
print('backup',len(a),flush=True)
c.close()
