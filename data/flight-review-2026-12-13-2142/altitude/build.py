from pathlib import Path
import csv,shutil
from pyulog import ULog
src=Path('../sitl13')
base=Path('../../../sim/gazebo/variants/qav250_flight13/qav250')
base.mkdir(parents=True,exist_ok=True)
s=(src/'mid/qav250/model.sdf').read_text()
s=s[:s.index('<!--')]+"""<!-- Flight 13 experimental profile. See ../README.md.
0.73 kg nominal with stock mono camera. Effective thrust coefficient fit to one real vertical segment.
Forward tilt 10 degrees. Pitch dynamics and contact remain approximate. -->
"""+s[s.index('<sdf '):]
(base/'model.sdf').write_text(s)
shutil.copy(src/'mid/qav250/model.config',base)
for i,file in [(11,next(Path('../../flight-review-2026-12-12-1333').glob('log_11*.ulg'))),(13,Path('../log_13.ulg'))]:
 u=ULog(str(file)); d=u.get_dataset('manual_control_setpoint').data
 with open(f'controls{i}.csv','w',newline='') as f:
  for j,t in enumerate(d['timestamp']):
   sec=(float(t)-u.start_timestamp)/1e6
   if sec<(6.51 if i==11 else 4.8):csv.writer(f).writerow([sec,*[float(d[k][j]) for k in ('pitch','roll','throttle','yaw')]])
 with open(f'match{i}.sh','w',newline='\n') as f:
  for k,v in u.initial_parameters.items():
   if k.startswith(('MC_','CA_ROTOR0_','CA_ROTOR1_','CA_ROTOR2_','CA_ROTOR3_','MPC_MAN_','MPC_THR_','THR_MDL','COM_SPOOL','MOT_SLEW','EKF2_HGT_REF','EKF2_GPS_CTRL','EKF2_REQ_GPS_H')):
    print(f'export PX4_PARAM_{k}={v}',file=f)
