import sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
p=Path(r'G:\DroneProject\data\first-flight-review\video-review');sys.path.insert(0,str(p/'python-deps'))
from pyulog import ULog
u=ULog(str(p.parent/'log_7_2026-12-11-12-46-18.ulg'))
z=next(x.data for x in u.data_list if x.name=='vehicle_attitude' and x.multi_id==0);t=(z['timestamp'].astype('int64')-int(u.start_timestamp))/1e6
# FRD X forward, Y right, Z down; equal-arm corner geometry; rotor-center relative down components
corners=np.array([[1,1,0],[-1,-1,0],[1,-1,0],[-1,1,0]],float)
print('normalized body corner offsets (front/right): M1 (+,+), M2 (-,-), M3 (+,-), M4 (-,+); z is world-down')
for v in [15.7,16.0,20.3,20.5,21.0,33.5,33.6,33.7,33.8,33.9,40.1,40.2,40.3,40.4,40.5,40.6]:
 winners=[]; angs=[]
 for off in np.arange(7.5,7.901,.05):
  i=np.clip(np.searchsorted(t,v-off,'right')-1,0,len(t)-1);q=[z[f'q[{j}]'][i] for j in [1,2,3,0]]; rot=Rotation.from_quat(q);angs.append(rot.as_euler('xyz',degrees=True)[:2]); heights=rot.apply(corners)[:,2];winners.append(int(np.argmax(heights))+1)
 angs=np.array(angs); print(f'video {v:.1f}: roll {angs[:,0].min():.1f}..{angs[:,0].max():.1f} pitch {angs[:,1].min():.1f}..{angs[:,1].max():.1f} lowest rotor centers '+','.join(f'M{i}:{winners.count(i)}/9' for i in range(1,5) if winners.count(i)))
print('Offsets 7.50..7.90 are a sensitivity analysis, not a formal confidence interval. The attitude is estimated, arms assumed equal, no landing-gear/propeller geometry or contact measurement. Highest down coordinate means nearest an ideal horizontal plane only.')
