from metrics import *
from pathlib import Path
for case in ['auto15','auto25']:
 if not Path(case+'.ulg').exists():continue
 read(case)
 u=ULog(case+'.ulg')
 print({k:u.initial_parameters[k] for k in ['MIS_TAKEOFF_ALT','EKF2_HGT_REF','CA_ROTOR0_AX','MPC_THR_HOVER']})
 b=np.genfromtxt(case+'.csv',delimiter=',',names=True).view(np.recarray)
 z=b[-100:];print('last 2s height mean min max, dist mean, speed, pitch, motor',np.round([z.h.mean(),z.h.min(),z.h.max(),z.dist.mean(),z.speed.mean(),z.p.mean(),z.motor.mean()],3))
 print('groundtruth span',np.ptp(u.get_dataset('vehicle_local_position_groundtruth').data['timestamp'])/1e6)
