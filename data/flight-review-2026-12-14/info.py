from pyulog import ULog
import numpy as np,glob
def load(i):
 f=glob.glob(f'*/{i}.csv')[0]
 return f.split('\\')[0],np.genfromtxt(f,delimiter=',',names=True).view(np.recarray),ULog(f.replace(str(i)+'.csv',f'log_{i}.ulg'))
if __name__=='__main__':
 for i in range(18,35):
  n,b,u=load(i); k=b.t[b.kill>0][0];a=b[b.t<k]
  def mm(x):return '%g..%g'%(round(min(x),1),round(max(x),1))
  print(i,'mode',np.unique(a.mode),'air',round(sum(a.land==0)*.02,2),'thr',round(max(a.thr)), 'h',mm(a.h),'up',mm(a.up),'p',mm(a.p),'r',mm(a.r),'yaw',mm(a.gyro),'V',mm(a.V),'A',mm(a.A),'%d%%'%(a.rem[-1]*100),'flags',*[int(max(x)) for x in [b.fs,b.warn,np.diff(b.reset),1-a.valid]],'torq',round(sum(a.torque==0)*.02,2))
  print([m.message for m in u.logged_messages if any(x in m.message.lower() for x in ('fail','reset','battery','takeoff','landed','crash','thrust','error'))][:6])
