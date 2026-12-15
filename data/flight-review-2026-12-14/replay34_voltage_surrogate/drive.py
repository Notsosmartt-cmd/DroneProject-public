from pymavlink import mavutil
import time,csv,os,bisect
assert os.listdir('/sys/class/net')==['lo'] or os.popen('ip -o link').read().count('\n')==1
case=os.environ['CASE']
seq=[list(map(float,r)) for r in csv.reader(open('controls.csv'))]
m=mavutil.mavlink_connection('udpout:127.0.0.1:18570',source_system=255,source_component=190)
launched=False;begin=time.monotonic();now=0;start=None;last=-1;first=None;armed=False
def cmd(n,*args):
 m.mav.command_long_send(1,1,n,0,*(list(args)+[0]*(7-len(args))))
while time.monotonic()-begin<180:
 msg=m.recv_match(blocking=True,timeout=.01)
 if msg:
  k=msg.get_type()
  if k in ('STATUSTEXT','COMMAND_ACK','HEARTBEAT'):print(now,msg)
  if k=='HEARTBEAT':armed=bool(msg.base_mode&128)
  if k=='ATTITUDE':
   now=msg.time_boot_ms/1000
   if first is None:first=now
 if time.monotonic()-last<.02:continue
 last=time.monotonic()
 m.mav.heartbeat_send(6,8,0,0,4)
 pitch=roll=yaw=0;th=-1
 if first!=None and now-first>8 and start==None:
  cmd(176,1,2);cmd(400,1);start=now;print('START',start)
 if start!=None:
  t=now-start
  if case.startswith('auto'):
   if t>=1.2 and not launched:
    cmd(22,0,0,0,float('nan'),float('nan'),float('nan'),float('nan')); launched=True
   if t>=18:cmd(400,0,21196);print('END',t);break
   m.mav.manual_control_send(1,0,0,500 if launched else 0,0,0)
   continue
  if t>=32.7:cmd(400,0,21196);print('END',t);break
  _,pitch,roll,th,yaw=seq[max(0,bisect.bisect_right([r[0] for r in seq],t)-1)]
  if case.startswith('bias') and t>=1.04:pitch-=10/35
 m.mav.manual_control_send(1,round(pitch*1000),round(roll*1000),round((th+1)*500),round(yaw*1000),0)
