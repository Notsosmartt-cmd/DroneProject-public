import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
p=Path(r'G:\DroneProject\data\first-flight-review\video-review');sys.path.insert(0,str(p/'python-deps'))
from pyulog import ULog
u=ULog(str(p.parent/'log_7_2026-12-11-12-46-18.ulg'));z=next(x.data for x in u.data_list if x.name=='actuator_outputs' and x.multi_id==1)
t=(z['timestamp'].astype('int64')-int(u.start_timestamp))/1e6
for i in np.where((t>36.3)&(t<37.2))[0]:print(f"{t[i]:.3f}",*[round(float(z[f'output[{j}]'][i])) for j in range(4)])
sr,x=wavfile.read(p/'flight-audio.wav');x=x.astype(float)/32768;y=sosfilt(butter(3,[500,2000],btype='bandpass',fs=sr,output='sos'),x);n=160
r=np.sqrt(np.mean(y[:len(y)//n*n].reshape(-1,n)**2,axis=1));tt=np.arange(len(r))*.01
print('Audio energy around end')
for i in np.where((tt>44.15)&(tt<44.55))[0][::2]:print(f'{tt[i]:.2f} {r[i]:.4f}')
