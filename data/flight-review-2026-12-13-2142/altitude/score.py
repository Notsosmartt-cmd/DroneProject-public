from pathlib import Path
import numpy as np
from pyulog import ULog
from scipy.spatial.transform import Rotation
for file in sorted(Path('.').glob('*.ulg')):
 u=ULog(str(file)); d=lambda n:u.get_dataset(n).data
 a=d('actuator_armed')
 if not a['armed'].any():print(file,'unarmed');continue
 t0=a['timestamp'][a['armed']>0][0]/1e6
 def t(x):return x['timestamp'].astype(float)/1e6-t0
 l=d('vehicle_local_position');s=d('estimator_event_flags');g=d('vehicle_local_position_groundtruth');v=d('vehicle_status')
 z=g['z'][0]-g['z'];r=np.hypot(g['x']-g['x'][0],g['y']-g['y'][0])
 print(file,u.initial_parameters['EKF2_HGT_REF'],u.initial_parameters['EKF2_REQ_GPS_H'],np.unique(v['nav_state'][t(v)>0]),max(v['failsafe']),t(s)[s['starting_gps_fusion']>0][:2],t(s)[s['reset_hgt_to_gps']>0][:2],np.ptp(l['z_reset_counter'][t(l)>=0]),np.unique(l['delta_z'])[-3:])
 for b,e in ([(0,3.3),(3.3,8),(8,9.9)] if 'alt' in file.name else ([(0,5.15),(5.15,6.5)] if 'second' in file.name else [(0,3.5),(3.5,4.75)])):
  m=(t(g)>=b)&(t(g)<e)
  if not m.any():continue
  print(b,e,'peak h,up,max dist,end h,end dist',np.round([max(z[m]),max(-g['vz'][m]),max(r[m]),z[m][-1],r[m][-1]],3))
