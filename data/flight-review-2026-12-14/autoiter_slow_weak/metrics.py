from pyulog import ULog
import numpy as np,sys
from scipy.spatial.transform import Rotation
def read(file):
 u=ULog(file+'.ulg');d=lambda n:u.get_dataset(n).data
 t0=d('actuator_armed')['timestamp'][d('actuator_armed')['armed']>0][0]/1e6
 def g(n,k):
  a=d(n);return a[k][(np.searchsorted(a['timestamp']/1e6-t0,t,'right')-1).clip(0)]
 t=np.arange(0,(15 if file=='auto1' else 18) if 'auto' in file else 4.8,.02)
 rc=lambda k:g('manual_control_setpoint',k)
 l=lambda k:g('vehicle_local_position_groundtruth',k)
 m=np.array([g('actuator_motors',f'control[{i}]') for i in range(4)])
 p=Rotation.from_quat(np.array([g('vehicle_attitude_groundtruth',f'q[{j}]') for j in [1,2,3,0]]).T).as_euler('xyz',degrees=True)[:,1]
 h=l('z')[0]-l('z');dist=np.hypot(l('x')-l('x')[0],l('y')-l('y')[0]);speed=np.hypot(l('vx'),l('vy'))
 a=np.array([t,(1+rc('throttle'))*50,rc('pitch')*100,rc('roll')*100,rc('yaw')*100,p,h,dist,speed,np.mean(m,0),g('vehicle_status','nav_state'),g('vehicle_status','failsafe'),-l('vz')]).T
 np.savetxt(file+'.csv',a,delimiter=',',header='t,thr,pitch,roll,yaw,p,h,dist,speed,motor,mode,fs,up',comments='',fmt='%.5f')
 print(file,'max h, dist, speed, last p, h, dist, speed, mode',np.round([h.max(),dist.max(),speed.max(),*a[-1,5:9]],3),np.unique(a[:,10]),a[:,11].max())
 if len(sys.argv)==2:print(np.round(a[::40 if 'auto' in file else 12],2))
for f in sys.argv[1:]:read(f)

