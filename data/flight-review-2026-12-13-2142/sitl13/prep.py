from pyulog import ULog
import csv
u=ULog('../log_13.ulg')
d=u.get_dataset('manual_control_setpoint').data
with open('controls.csv','w',newline='') as f:
 for j,t in enumerate(d['timestamp']):
  s=(float(t)-u.start_timestamp)/1e6
  if s<4.8:csv.writer(f).writerow([s,*[float(d[k][j]) for k in ('pitch','roll','throttle','yaw')]])
with open('match.sh','w') as f:
 for k,v in u.initial_parameters.items():
  if k.startswith(('MC_','CA_ROTOR0_','CA_ROTOR1_','CA_ROTOR2_','CA_ROTOR3_','MPC_MAN_','MPC_THR_','THR_MDL','COM_SPOOL','MOT_SLEW')):print(f'export PX4_PARAM_{k}={v}',file=f)
