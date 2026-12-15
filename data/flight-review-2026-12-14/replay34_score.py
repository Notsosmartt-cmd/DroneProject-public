import re,sys
from pathlib import Path
import numpy as np
from pyulog import ULog
from scipy.spatial.transform import Rotation
case=sys.argv[1]; p=Path(case); txt=next(p.glob('*.txt')).read_text(); start=float(re.search(r'START ([\d.]+)',txt).group(1)); u=ULog(str(next(p.glob('*.ulg'))));real=ULog('Sixth/log_34.ulg')
def series(u,n,k,t):
 d=u.get_dataset(n).data;return np.interp(t,d['timestamp']/1e6,d[k])
t=np.arange(0,32.5,.1); ts=t+start;tr=t+real.start_timestamp/1e6
simh=-series(u,'vehicle_local_position_groundtruth','z',ts);simh-=simh[0]
rh=-series(real,'vehicle_local_position','z',tr);rh-=rh[0]
sv=-series(u,'vehicle_local_position_groundtruth','vz',ts);rv=-series(real,'vehicle_local_position','vz',tr)
sm=np.mean([series(u,'actuator_motors',f'control[{j}]',ts) for j in range(4)],axis=0);rm=np.mean([series(real,'actuator_motors',f'control[{j}]',tr) for j in range(4)],axis=0)
control=series(u,'manual_control_setpoint','throttle',ts);actual=series(real,'manual_control_setpoint','throttle',tr)
np.savetxt(p/'compare.csv',np.array([t,simh,rh,sv,rv,sm,rm,control,actual]).T,delimiter=',',header='t,sim_groundtruth_h,real_estimated_h,sim_up,real_estimated_up,sim_motor,real_motor,sim_stick,real_stick',comments='')
print(case,'start',start,'stick mae',round(np.mean(abs(actual-control)),3),'height peak sim/real',round(max(simh),2),round(max(rh),2),'velocity rmse',round(np.sqrt(np.mean((sv-rv)**2)),3),'motor mae',round(np.mean(abs(sm-rm)),3),'mode',np.unique(u.get_dataset('vehicle_status').data['nav_state']))
for a,b in [(4,10),(12,22),(26,30)]:
 z=(t>=a)&(t<b); print(a,b,'h',round(np.mean(simh[z]),2),round(np.mean(rh[z]),2),'up',round(np.mean(sv[z]),2),round(np.mean(rv[z]),2),'motor',round(np.mean(sm[z]),2),round(np.mean(rm[z]),2))
