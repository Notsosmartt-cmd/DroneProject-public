from pathlib import Path
from pyulog import ULog
import csv,shutil
root=Path('.'); src=root/'test1.5'; u=ULog('Sixth/log_34.ulg'); d=u.get_dataset('manual_control_setpoint').data
for name,thrust,speed in [('baseline',1,1),('thrust_low',.8,1),('voltage_surrogate',1,10.5/11.5)]:
 p=root/('replay34_'+name);p.mkdir(exist_ok=True)
 for f in ['run.sh','drive.py','match.sh','metrics.py']:shutil.copy(src/f,p/f)
 with (p/'controls.csv').open('w',newline='') as f:
  w=csv.writer(f)
  for j,t in enumerate(d['timestamp']):
   s=(float(t)-u.start_timestamp)/1e6
   if 0<=s<=32.7:w.writerow([s,*[float(d[k][j]) for k in ('pitch','roll','throttle','yaw')]])
 model=p/'model'/'qav250';shutil.copytree('../../sim/gazebo/variants/qav250_flight13/qav250',model,dirs_exist_ok=True)
 q=model/'model.sdf';s=q.read_text().replace('1.925036e-06',str(1.925036e-6*thrust)).replace('<maxRotVelocity>1860.0</maxRotVelocity>',f'<maxRotVelocity>{1860*speed}</maxRotVelocity>');q.write_text(s,newline='\n')
 q=p/'run.sh';s=q.read_text().replace('export YAW_MODEL_DIR=/mnt/g/DroneProject/sim/gazebo/variants/qav250_flight13','export YAW_MODEL_DIR="$PWD/model"').replace('hover34_$CASE','replay34_$CASE');q.write_text(s,newline='\n')
 q=p/'drive.py';s=q.read_text().replace('cmd(176,1,7);cmd(400,1)','cmd(176,1,2);cmd(400,1)').replace('if t>=4.8:', 'if t>=32.7:');q.write_text(s,newline='\n')
