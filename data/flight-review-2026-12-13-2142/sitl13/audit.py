from pyulog import ULog
import numpy as np
for i in range(12,18):
 u=ULog(f'../log_{i}.ulg'); b=u.get_dataset('battery_status').data
 x=b['voltage_v'];t=(b['timestamp'].astype(float)-u.start_timestamp)/1e6
 print(i,len(x),np.round(x.min(),3),np.round(x.max(),3),np.round(t[x>12.7575],2),np.round(t[b['faults']>0],2),[(round((m.timestamp-u.start_timestamp)/1e6,2),m.message) for m in u.logged_messages if 'over voltage' in m.message])
u=ULog('replay.ulg'); print([(k,u.initial_parameters.get(k)) for k in ['MC_PITCHRATE_P','MPC_THR_HOVER','CA_ROTOR0_AX','CA_ROTOR0_PX','MIS_TAKEOFF_ALT']])
for n in ['vehicle_local_position_groundtruth','manual_control_setpoint','actuator_armed']:
 d=u.get_dataset(n).data;print(n,d['timestamp'][0],d['timestamp'][-1],len(d['timestamp']))
 if 'armed' in d:print('arm',d['timestamp'][d['armed']>0][0])
 if 'z' in d:print('height',np.min(d['z']),d['z'][0],d['z'][-1])
