import sys
sys.path.insert(0, r'G:\DroneProject\data\first-flight-review\video-review\python-deps')
import numpy as np, scipy.signal as sig, scipy.io.wavfile as wav, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from pyulog import ULog
p=Path(r'G:\DroneProject\data\first-flight-review\video-review')
sr,x=wav.read(p/'flight-audio.wav'); x=x.astype(float)/32768
fig,ax=plt.subplots(3,1,figsize=(16,10),sharex=True)
t=np.arange(len(x))/sr
ax[0].plot(t,x,lw=.25);ax[0].set_ylabel('waveform')
f,tt,z=sig.stft(x,sr,nperseg=1024,noverlap=768); ax[1].pcolormesh(tt,f,20*np.log10(np.maximum(abs(z),1e-7)),vmin=-80,vmax=-20,shading='auto',cmap='magma');ax[1].set_ylim(0,5000);ax[1].set_ylabel('frequency Hz')
for lo,hi in [(100,500),(500,2000),(2000,6000)]:
 sos=sig.butter(3,[lo,hi],btype='bandpass',fs=sr,output='sos'); a=sig.sosfilt(sos,x); N=800; e=np.sqrt(np.mean(a[:len(a)//N*N].reshape(-1,N)**2,axis=1)); ax[2].plot(np.arange(len(e))*.05,e,label=f'{lo}-{hi} Hz')
ax[2].legend();ax[2].set_xlabel('video seconds');ax[2].set_ylabel('RMS');ax[2].set_xticks(np.arange(0,48,2));[a.grid() for a in ax];fig.tight_layout();fig.savefig(p/'audio-spectrogram.png',dpi=130)
for name in ['log_6_2026-12-11-12-45-30.ulg','log_7_2026-12-11-12-46-18.ulg']:
 u=ULog(str(p.parent / name));d={q.name:q.data for q in u.data_list if q.multi_id==0}; print(name,'bootstart',u.start_timestamp/1e6)
 for topic,fields in [('actuator_armed',['armed','kill']),('vehicle_status',['nav_state']),('action_request',['action','source'])]:
  z=d[topic]; ts=(z['timestamp'].astype('int64')-int(u.start_timestamp))/1e6
  for key in fields:
   v=z[key]; inds=np.r_[0,np.where(np.diff(v)!=0)[0]+1];print(topic,key,[(round(float(ts[i]),2),int(v[i])) for i in inds])
