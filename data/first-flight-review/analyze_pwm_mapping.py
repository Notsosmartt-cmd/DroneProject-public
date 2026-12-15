from pathlib import Path
import numpy as np
from pyulog import ULog
u=ULog('/mnt/g/DroneProject/data/first-flight-review/log_7_2026-12-11-12-46-18.ulg')
d={(x.name,x.multi_id):x.data for x in u.data_list}
m=d['actuator_motors',0]; o=d['actuator_outputs',1]; t=m['timestamp']; rel=(t-u.start_timestamp)/1e6
idx=np.clip(np.searchsorted(o['timestamp'],t,side='right')-1,0,len(o['timestamp'])-1)
a=np.column_stack([m[f'control[{i}]'] for i in range(4)]); p=np.column_stack([o[f'output[{i}]'][idx] for i in range(4)])
# Between 1 and 36.5 seconds, during the attempt before kill; map AUX 1-4 to motors 4,1,2,3.
mask=(rel>=1)&(rel<36.5)&np.all(np.isfinite(a),axis=1)
for i,ch in enumerate([1,2,3,0]):
 good=mask&(p[:,ch]>=800)&(p[:,ch]<=2200)
 print(f'Motor {i+1} AUX {ch+1}: pairs {good.sum()}, PWM min/median/max {np.min(p[good,ch]):.0f}/{np.median(p[good,ch]):.0f}/{np.max(p[good,ch]):.0f} us; command/PWM correlation {np.corrcoef(a[good,i],p[good,ch])[0,1]:.3f}')
print('M2 command >=0.99:')
q=mask&(a[:,1]>=.99)&(p[:,2]>=800)
print('samples',q.sum(),'AUX3 PWM min/median/max',np.percentile(p[q,2],[0,50,100]).round(0).tolist())
print('PWM is logged controller output, not independent electrical or RPM measurement; correlation does not identify physical thrust.')
