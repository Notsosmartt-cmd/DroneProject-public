import time,json,pathlib
from pymavlink import mavutil as m
p=pathlib.Path('data/pixhawk-altitude-2026-12-13');c=m.mavserial('COM3',115200,source_system=255,source_component=190);h=c.wait_heartbeat(timeout=5);assert h and h.autopilot==12 and not h.base_mode&128
s,k=h.get_srcSystem(),h.get_srcComponent();c.mav.command_long_send(s,k,246,0,1,0,0,0,0,0,0);time.sleep(2);c.close()
for _ in range(20):
 try:
  time.sleep(1);c=m.mavserial('COM3',115200,source_system=255,source_component=190);h=c.wait_heartbeat(timeout=3)
  if h:break
  c.close()
 except Exception:pass
else:raise RuntimeError('reconnect failed')
c.mav.param_request_list_send(s,k);a={};end=time.monotonic()+45;count=None
while time.monotonic()<end:
 x=c.recv_match(type='PARAM_VALUE',blocking=True,timeout=2)
 if x:
  a[x.param_id]={'value':x.param_value,'type':x.param_type,'index':x.param_index};count=x.param_count
  if len(a)==count:break
assert len(a)==count and count>1000
(p/'after-reboot.json').write_text(json.dumps(a,indent=2));before=json.loads((p/'before.json').read_text());diff={k:[before[k]['value'],v['value']] for k,v in a.items() if k in before and before[k]['value']!=v['value']};(p/'diff.json').write_text(json.dumps(diff,indent=2));print('parameters',len(a),'diff',diff);assert abs(a['BAT1_V_FILT']['value']-.2)<1e-5 and a['EKF2_HGT_REF']['value']==0
c.close()
