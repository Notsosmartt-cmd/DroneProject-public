import sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
p=Path(r'G:\DroneProject\data\first-flight-review\video-review');sys.path.insert(0,str(p/'python-deps'))
from pyulog import ULog
u=ULog(str(p.parent/'log_7_2026-12-11-12-46-18.ulg'));d={x.name:x.data for x in u.data_list if x.multi_id==0}; t0=int(u.start_timestamp); off=7.7
def at(n,t):
 z=d[n]; tt=(z['timestamp'].astype('int64')-t0)/1e6; i=int(np.clip(np.searchsorted(tt,t,'right')-1,0,len(tt)-1)); return {k:v[i] for k,v in z.items()}
print('video/log seconds, M1-4 command, RC throttle normalised, roll-pitch degrees, rate integrators, landed status; candidate offset 7.70 s')
for vtime in [10.5,14.0,15.4,15.7,16.0,18.2,19.8,20.5,21.3,23.5,28.0,30.0,33.3,33.7,34.0,39.8,40.3,40.5,41.2,44.2]:
 t=vtime-off; m=at('actuator_motors',t);a=at('vehicle_attitude',t); r=at('rate_ctrl_status',t);rc=at('manual_control_setpoint',t);l=at('vehicle_land_detected',t)
 q=[a[f'q[{i}]'] for i in [1,2,3,0]]; ang=Rotation.from_quat(q).as_euler('xyz',degrees=True)
 print(f'{vtime:4.1f}/{t:5.2f} M '+','.join(f"{m[f'control[{i}]']:.2f}" for i in range(4))+f" thr={(rc['throttle']+1)/2:.2f} rp={ang[0]:.1f},{ang[1]:.1f} integ={r['rollspeed_integ']:.2f},{r['pitchspeed_integ']:.2f},{r['yawspeed_integ']:.2f} landed={int(l['landed'])} contact={int(l['ground_contact'])}")
