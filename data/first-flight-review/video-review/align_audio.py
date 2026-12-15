import sys
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import wavfile
p=Path(r'G:\DroneProject\data\first-flight-review\video-review');sys.path.insert(0,str(p/'python-deps'))
from pyulog import ULog
u=ULog(str(p.parent/'log_7_2026-12-11-12-46-18.ulg'));d={x.name:x.data for x in u.data_list if x.multi_id==0};t0=int(u.start_timestamp)
def ts(z):return (z['timestamp'].astype('int64')-t0)/1e6
m=d['actuator_motors'];tm=ts(m);v=np.column_stack([m[f'control[{i}]'] for i in range(4)]);v=np.nan_to_num(v,nan=0);v=np.clip(v,0,1)
g=d['vehicle_angular_velocity'];tg=ts(g);gm=np.sqrt(sum(g[f'xyz[{i}]']**2 for i in range(3)))
a=d['actuator_armed'];ta=ts(a)
sr,x=wavfile.read(p/'flight-audio.wav');x=x.astype(float)/32768;sos=butter(3,[500,2000],btype='bandpass',fs=sr,output='sos');y=sosfilt(sos,x);N=800;env=np.sqrt(np.mean(y[:len(y)//N*N].reshape(-1,N)**2,axis=1));te=(np.arange(len(env))+.5)*.05
motion=np.genfromtxt(p/'frame-motion.csv',delimiter=',',names=True)
# Evaluate overlap pre-kill, in windows where video has rotor noise; use continuous signals, test offsets independently.
offsets=np.arange(3,11,.05);scores=[]
for off in offsets:
 q=(te>=8)&(te<44)&(te-off>=0)&(te-off<36.58)
 x1=np.interp(te[q]-off,tm,v.mean(axis=1));y1=env[q]
 scores.append(np.corrcoef(x1,y1)[0,1])
print('top offsets video minus log-start, sound vs mean motor command:')
for i in np.argsort(scores)[-8:][::-1]:print(round(offsets[i],2),round(scores[i],3))
# fixed post-motor stop landmark: use video cutoff bracket 44.20-44.45 and kill 36.58
print('candidate kill alignment from rotor-like sound cutoff: offset 7.62-7.87s; cutoff is acoustic, not uniquely verified.')
off=7.72
fig,axs=plt.subplots(4,1,figsize=(16,10),sharex=True)
axs[0].plot(te,env,color='black');axs[0].set_ylabel('audio RMS\n500-2000 Hz')
for i in range(4):axs[1].plot(tm[tm<36.58]+off,v[tm<36.58,i],label=f'M{i+1}',lw=.8)
axs[1].legend(ncol=4);axs[1].set_ylabel('motor command')
axs[2].plot(tg+off,gm);axs[2].set_ylabel('gyro magnitude\nrad/s')
axs[3].plot(motion['video_seconds'],motion['mean_absolute_pixel_difference']);axs[3].set_ylabel('frame difference');axs[3].set_xlabel('video seconds (approx)')
for ax in axs:
 for x in [off,off+21.3,off+36.58]:ax.axvline(x,color='red',ls='--',alpha=.6)
 ax.set_xlim(0,47.46);ax.set_xticks(np.arange(0,48,2));ax.grid(alpha=.3)
fig.suptitle('Candidate offset 7.72 s: log start, mode change, kill marked; alignment remains provisional');fig.tight_layout();fig.savefig(p/'candidate-audio-log-alignment.png',dpi=140)
for vt in [10.5,14,16,18,19.5,21,23,28,33.5,36,40,41.5,44.3]:
 t=vt-off;i=np.clip(np.searchsorted(tm,t),0,len(tm)-1); print('video',vt,'log',round(t,2),'commands',np.round(v[i],2).tolist(),'gyro',round(float(np.interp(t,tg,gm)),2))
