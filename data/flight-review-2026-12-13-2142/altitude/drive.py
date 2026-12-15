from pymavlink import mavutil
import time,csv,os,bisect
assert os.listdir('/sys/class/net')==['lo'] or os.popen('ip -o link').read().count('\n')==1
case=os.environ['CASE']
seq=[list(map(float,r)) for r in csv.reader(open('controls'+os.environ['NUM']+'.csv'))]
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
  cmd(176,1,2 if case.startswith("alt") else 7);cmd(400,1);start=now;print('START',start)
 if start!=None:
  t=now-start
  if case.startswith('alt'):
   if t>=10:cmd(400,0,21196);print('END',t);break
   bias=-252 if 'Trim' in case and t>=1.3 else 0
   m.mav.manual_control_send(1,bias,0,0 if t<1.3 else (780 if t<3.3 else 500) if case.startswith('altShort') else (850 if t<4.5 else 500),0,0)
   continue
  if t>=(6.51 if case.startswith('second') else 4.8):cmd(400,0,21196);print('END',t);break
  _,pitch,roll,th,yaw=seq[max(0,bisect.bisect_right([r[0] for r in seq],t)-1)]

 m.mav.manual_control_send(1,round(pitch*1000),round(roll*1000),round((th+1)*500),round(yaw*1000),0)
