from pyulog import ULog
from scipy.spatial.transform import Rotation
import numpy as np
for f in ['../log_13','rawMid','rawMid2','biasMid','autoMid','autoMidGain']:
 u=ULog(f+'.ulg');d=lambda n:u.get_dataset(n).data
 t0=u.start_timestamp/1e6 if f.startswith('.') else d('actuator_armed')['timestamp'][d('actuator_armed')['armed']>0][0]/1e6
 a=d('vehicle_attitude_setpoint');t=a['timestamp']/1e6-t0
 p=Rotation.from_quat(np.stack([a['q_d[%d]'%k] for k in [1,2,3,0]],1)).as_euler('xyz',degrees=True)[:,1]
 print(f,'sp max',p[(t>1)&(t<2.55)].max(),'drops',len(u.dropouts))
 a=d('manual_control_setpoint'); t=a['timestamp']/1e6-t0
 print('first thr',t[np.where((t>=0)&(a['throttle']>-.5))[0][0]],'peak pitch stick',min(a['pitch'][(t>=0)&(t<3)]))
