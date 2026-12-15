"""Isolated Gazebo/PX4 exploratory yaw driver; requires a private network namespace."""
import csv, math, os, time
from pymavlink import mavutil

if os.environ.get('YAW_PRIVATE_NET') != '1':
    raise SystemExit('Refusing to run without private network wrapper')
path='/mnt/g/DroneProject/data/flight-review-2026-12-12-1333/gazebo-yaw-'+os.environ.get('YAW_CASE','baseline')+'-telemetry.csv'
m=mavutil.mavlink_connection('udpout:127.0.0.1:18570',source_system=255,source_component=190)
start=time.monotonic(); last=0; armed=False; started=False
with open(path,'w',newline='') as f:
    writer=csv.writer(f); writer.writerow(['wall_s','message','value1','value2','value3','value4'])
    while time.monotonic()-start<45:
        t=time.monotonic()-start
        if t-last>=0.05:
            last=t
            m.mav.heartbeat_send(6,8,0,0,4)
            # Positive yaw and medium throttle after an initial low-throttle arming period.
            throttle=0 if t<20 else int(os.environ.get('YAW_THROTTLE','480'))
            yaw=0 if t<23 else 450
            m.mav.manual_control_send(1,0,0,throttle,yaw,0)
        if t>12 and not started:
            # Commands are sent only inside the private network, to SITL.
            m.mav.command_long_send(1,1,176,0,1,7,0,0,0,0,0)
            m.mav.command_long_send(1,1,400,0,1,21196,0,0,0,0,0)
            started=True
        msg=m.recv_match(blocking=False)
        if msg:
            k=msg.get_type()
            if k=='HEARTBEAT':
                armed=bool(msg.base_mode&128); writer.writerow([round(t,3),k,msg.base_mode,msg.custom_mode,int(armed),''])
            elif k=='ATTITUDE': writer.writerow([round(t,3),k,msg.roll,msg.pitch,msg.yaw,msg.yawspeed])
            elif k=='COMMAND_ACK': writer.writerow([round(t,3),k,msg.command,msg.result,'',''])
            elif k=='STATUSTEXT': writer.writerow([round(t,3),k,msg.text,'','',''])
    m.mav.command_long_send(1,1,400,0,0,21196,0,0,0,0,0)
print('baseline telemetry:',path)
