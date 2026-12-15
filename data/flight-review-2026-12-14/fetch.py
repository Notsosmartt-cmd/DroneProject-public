import os,time,datetime as dt
os.environ['MAVLINK20']='1'
from pymavlink import mavutil as m
c=m.mavserial('COM3',115200,source_system=255,source_component=190)
h=c.wait_heartbeat(timeout=4)
assert h.autopilot==12 and not h.base_mode&128
t=(h.get_srcSystem(),h.get_srcComponent())
c.mav.log_request_list_send(*t,0,65535)
logs={}
while (a:=c.recv_match(type='LOG_ENTRY',blocking=True,timeout=3)):
 logs[a.id]=a
 print(a,dt.datetime.fromtimestamp(a.time_utc),flush=True)
 if len(logs)==a.num_logs:break
try:
 for i,a in logs.items():
  if i<18 or not a.size:continue
  name=f'log_{i}.ulg'
  if os.path.exists(name):continue
  data=bytearray(a.size); todo=set(range(0,a.size,90))
  while todo:
   start=min(todo);prev=len(todo)
   c.mav.log_request_data_send(*t,i,start,a.size-start)
   while (p:=c.recv_match(type='LOG_DATA',blocking=True,timeout=1)):
    if p.id==i and p.ofs in todo and p.count==min(90,a.size-p.ofs):
     data[p.ofs:p.ofs+p.count]=bytes(p.data[:p.count]);todo.remove(p.ofs)
    if not todo:break
   assert len(todo)<prev
  assert data.startswith(b'ULog')
  open(name,'xb').write(data)
  print('saved',name,flush=True)
finally:
 c.mav.log_request_end_send(*t);c.close()

