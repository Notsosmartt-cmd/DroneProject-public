import sys
from pathlib import Path
import numpy as np
p=Path(r'G:\DroneProject\data\first-flight-review\video-review');sys.path.insert(0,str(p/'python-deps'))
from pyulog import ULog
u=ULog(str(p.parent/'log_7_2026-12-11-12-46-18.ulg'));d={x.name:x.data for x in u.data_list if x.multi_id==0}
for n in ['rate_ctrl_status','manual_control_setpoint','vehicle_land_detected','vehicle_thrust_setpoint']:
 print(n,list(d[n].keys()))
