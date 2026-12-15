from show import *
from pyulog import ULog
import matplotlib.pyplot as plt
import cv2,glob,os
from scipy.spatial.transform import Rotation
def vec(u,lo,hi):
 d=u.get_dataset('vehicle_acceleration').data
 t=(d['timestamp'].astype(float)-u.start_timestamp)*1e-6
 at=u.get_dataset('vehicle_attitude').data
 rot=Rotation.from_quat(np.stack([at[f'q[{i}]'] for i in [1,2,3,0]],1)[np.searchsorted(at['timestamp'],d['timestamp'],'right').clip(1)-1])
 x,y,z=np.stack([d[f'xyz[{k}]'] for k in range(3)])
 mask=(t>=lo)&(t<hi)
 v=rot.apply(np.stack([x,y,z],1))
 f=Rotation.from_euler('z',-rot.as_euler('xyz')[:,2]).apply(v)
 print(lo,hi,'angle',np.degrees(np.arctan2(x[mask].mean(),-z[mask].mean())),'hor',f[mask,0].mean(),'up',-v[mask,2].mean()-9.81)
for l,h in [(2.1,3.4),(2.2,2.6),(2.8,3.4),(3.6,4.1)]:vec(ULog('log_13.ulg'),l,h)
vec(ULog(glob.glob(os.path.expanduser('~/Documents/QGroundControl/Logs/log_11*.ulg'))[0]),4.5,4.85)
fig=plt.figure(figsize=(12,10),facecolor='white')
grid=fig.add_gridspec(6,4,height_ratios=[1.25,1,1,1,1,.7],hspace=.37)
for n,t in enumerate([191.1,192.0,192.6,193.6]):
 ax=fig.add_subplot(grid[0,n]);cap=cv2.VideoCapture('../../ThirdManualFlight.MOV');cap.set(0,1000*t);ok,im=cap.read();cap.release()
 ax.imshow(im[495:920,590:1440,::-1]);ax.axis('off');ax.set_title('03:%04.1f'%(t-180))
fig.suptitle('ThirdManualFlight   /   Log 13     •     Climb, descent and second movement',fontsize=17,y=.98)
s=np.load('s.npy')
for k,(label,lines) in enumerate([('Stick (%)',[(a.thr,'Throttle'),(a.pitch,'Pitch stick')]),('Nose up (°)',[(a.ps,'Requested'),(a.p,'Measured'),(a.p*0+10,'10° reference')]),('Vertical (m/s)',[(a.up,'Estimated climb rate')]),('Motor command',[(a['m'+str(i)],f'M{i}') for i in range(1,5)]),('Audio (rel. dB)',[])]):
 ax=fig.add_subplot(grid[k+1,:]);ax.grid(alpha=.18)
 for (x,name),color in zip(lines,['#036177','#cc5023','#9470bd','#82a82b']):
  ax.plot(189.11+a.t,np.where(a.kill>0,np.nan,x) if k==3 else x,label=name,color=color,lw=1.7)
 if not lines:ax.plot(np.arange(len(s))/10+.05,10*np.log10((s[:,65:260]**2).mean(1)),color='#036177')
 else:ax.legend(loc='upper left',ncol=4,fontsize=8)
 ax.set_xlim(190,194.4);ax.set_ylabel(label)
 if k==3:ax.set_ylim(0,.85)
 if k==2:ax.set_ylim(-1.35,1.4)
 for t,name in [(191.56,'Throttle down'),(192.61,'Contact'),(193.91,'Kill')]:
  ax.axvline(t,ls=':',color='#444')
  if k==0:ax.text(t,63,name,ha='center',fontsize=9)
 if k==0:ax.set_ylim(-35,94)
 if k==4:ax.set_xlabel('Video time (seconds)   •   approximate sync ±0.2 s   •   commands are masked at kill and do not measure RPM')
plt.subplots_adjust(top=.925,bottom=.07,left=.09,right=.96)
fig.savefig('timeline.png',dpi=155);fig.savefig('preview.jpg',dpi=68)
