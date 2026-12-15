import csv,json,numpy as np
from scipy.spatial.transform import Rotation,Slerp
from pathlib import Path
p=Path('//wsl.localhost/Ubuntu-24.04/home/user/node_logs');d=json.loads((p/'gf_follow_flight.json').read_text());frames=d['frames'];t=np.array([x['sim_s'] for x in frames]);pose=np.array([x['drone'] for x in frames]);rot=Rotation.from_quat(pose[:,[4,5,6,3]]);slerp=Slerp(t,rot);offset=np.array(d['camera_offset']);pos=pose[:,:3]+rot.apply(np.tile(offset,(len(t),1)))
rows=list(csv.DictReader(open(p/'follow_mpfb_20261211_0930/run_20261211_093119_vision.csv')))
with open('G:/DroneProject/data/ground-flow-2026-12-14/frames.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['index','time','height','north','east','yaw','pitch','roll','yaw_late','pitch_late','roll_late'])
 for r in rows:
  if r['rec_index'] in ('','-1'):continue
  ix=int(r['rec_index']);s=float(r['stamp_s']);
  if s<t[0]+.1 or s>t[-1]-.1:continue
  v=np.array([np.interp(s,t,pos[:,j]) for j in range(3)]);a=slerp([s,s-.05]).as_euler('xyz',degrees=True);roll,pitch,yaw=a[0];r2,p2,y2=a[1];w.writerow([ix,s,v[2],v[1],v[0],90-yaw,-pitch,roll,90-y2,-p2,r2])

