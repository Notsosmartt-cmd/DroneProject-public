import numpy as np,cv2,scipy.io.wavfile as wav
_,x=wav.read('sound.wav')
a=x[:len(x)//1600*1600].reshape(-1,1600)
s=np.abs(np.fft.rfft(a*np.hanning(1600)))
np.save('s.npy',s)
def sheet(ts,name,n=5,w=200,crop=None):
 ims=[]
 for t in ts:
  im=cv2.imread('f%04d.jpg'%(int(t*4)+1))
  if crop:
   l,u,r,b=crop;im=im[u:b,l:r]
  im=cv2.resize(im,(w,round(w*im.shape[0]/im.shape[1])))
  cv2.putText(im,str(t),(3,17),0,.52,(0,255,255),2)
  ims.append(im)
 while len(ims)%n:ims.append(ims[-1]*0)
 cv2.imwrite(name+'.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
if __name__=='__main__':
 sheet(range(0,309,6),'survey')
 cv2.imwrite('sound.jpg',cv2.applyColorMap(cv2.resize(np.clip((20*np.log10(1+s[:,:300].T[::-1])-50)*4,0,255).astype('uint8'),(1240,230)),2))
