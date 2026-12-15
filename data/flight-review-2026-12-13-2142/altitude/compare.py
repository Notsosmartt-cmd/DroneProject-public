from pyulog import ULog
import numpy as np, glob
for p in [glob.glob('../../flight-review-2026-12-12-1333/log_11*.ulg')[0],'../log_13.ulg','second.ulg','third.ulg']:
 u=ULog(p);d=lambda n:u.get_dataset(n).data
 a=d('actuator_armed');t0=u.start_timestamp/1e6 if '/' in p else a['timestamp'][a['armed']>0][0]/1e6
 def g(n,k):
  b=d(n);return b[k][(np.searchsorted(b['timestamp']/1e6-t0,t,'right')-1).clip(0)]
 t=np.arange(3.8,5.6,.1) if '11' in p or 'second' in p else np.arange(1.8,3.55,.1)
 print(p)
 print(np.round(np.stack([t,50*(1+g('manual_control_setpoint','throttle')),np.mean([g('actuator_motors',f'control[{i}]') for i in range(4)],0),-g('vehicle_local_position','vz'),-g('vehicle_acceleration','xyz[2]'),g('vehicle_acceleration','xyz[0]')],1),2))
