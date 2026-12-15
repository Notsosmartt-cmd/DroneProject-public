import numpy as np
from scipy.io.wavfile import read
from scipy.signal import find_peaks
for n in ['Fourth','Fifth','Sixth']:
 f,x=read(n+'/audio.wav')
 a=np.abs(np.fft.rfft(x[:len(x)//800*800].reshape(-1,800)*np.hanning(800)))
 db=10*np.log10(1+(a[:,33:130]**2).mean(1))
 np.save(n+'/audio',db)
 print(n,np.percentile(db,[10,50,90,99]).round())
 for th in [85,95]:
  j=np.where(db>th)[0];print(th,[(round(y[0]/20,2),round(y[-1]/20,2)) for y in np.split(j,np.where(np.diff(j)>10)[0]+1) if len(y)>7][:24])
