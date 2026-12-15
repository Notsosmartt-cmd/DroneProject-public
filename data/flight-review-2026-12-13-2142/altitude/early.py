from pyulog import ULog
import numpy as np
u=ULog('../log_13.ulg')
print([d.name for d in u.data_list if any(k in d.name for k in ['power','battery','adc','volt'])])
print({k:v for k,v in u.initial_parameters.items() if k in ['MPC_ALT_MODE','MPC_TKO_SPEED','MPC_TKO_RAMP_T','MPC_THR_HOVER','COM_FLTMODE1','COM_FLTMODE2','COM_FLTMODE3','COM_FLTMODE4','COM_FLTMODE5','COM_FLTMODE6','MPC_Z_VEL_MAX_UP','MPC_Z_VEL_MAX_DN']})
for f in ['altLateBaro','altLateGps','altLateBaro2','altLateGps2']:
 u=ULog(f+'.ulg');d=lambda n:u.get_dataset(n).data
 a=d('actuator_armed');t0=a['timestamp'][a['armed']>0][0]/1e6
 l=d('vehicle_local_position_groundtruth');t=l['timestamp']/1e6-t0
 r=np.hypot(l['x']-l['x'][0],l['y']-l['y'][0])
 print(f,np.round(np.interp([3.5,4,4.5,5,6],t,r),2),np.round(np.interp([3.5,4,4.5,5,6],t,l['z'][0]-l['z']),2))
