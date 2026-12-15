from pyulog import ULog
from scipy.spatial.transform import Rotation
import numpy as np
def review(i):
 u=ULog(f'log_{i}.ulg')
 d=lambda n:u.get_dataset(n).data
 t0=u.start_timestamp/1e6
 t=np.arange(0,u.last_timestamp/1e6-t0,.02)
 def g(n,k):
  b=d(n); idx=np.searchsorted(b['timestamp']/1e6-t0,t,'right')-1
  return b[k][idx.clip(0)].astype(float)
 def att(n,k):
  q=np.stack([g(n,k+f'[{j}]') for j in [1,2,3,0]],1)
  return Rotation.from_quat(q).as_euler('xyz',degrees=True).T
 r,p,y=att('vehicle_attitude','q');rs,ps,_=att('vehicle_attitude_setpoint','q_d')
 a=lambda k:g('actuator_armed',k)
 l=lambda k:g('vehicle_local_position',k)
 b=lambda k:g('battery_status',k)
 rc=lambda k:g('manual_control_setpoint',k)
 v=lambda k:g('vehicle_status',k)
 motors=np.array([g('actuator_motors',f'control[{j}]') for j in range(4)])
 gyro=g('vehicle_angular_velocity','xyz[2]')*57.296
 z=l('z')
 ac=np.linalg.norm([g('vehicle_acceleration',f'xyz[{j}]') for j in range(3)],axis=0)
 tab=dict(t=t,thr=(1+rc('throttle'))*50,roll=rc('roll')*100,pitch=rc('pitch')*100,yaw=rc('yaw')*100,rs=rs,r=r,ps=ps,p=p,y=y,ys=g('vehicle_rates_setpoint','yaw')*57.296,gyro=gyro,h=z[0]-z,up=-l('vz'),acc=ac,V=b('voltage_v'),A=b('current_a'),m1=motors[0],m2=motors[1],m3=motors[2],m4=motors[3],kill=a('kill'),armed=a('armed'),torque=g('control_allocator_status','torque_setpoint_achieved'),mode=v('nav_state'),fs=v('failsafe'),xy=l('xy_valid'),z=l('z_valid'),valid=rc('valid'),warn=b('warning'))
 np.savetxt(f'{i}.csv',np.array(list(tab.values())).T,delimiter=',',header=','.join(tab),comments='',fmt='%.5f')
 print(i,round(t0,2),len(u.dropouts),[round(u.initial_parameters[f'CA_ROTOR{j}_AX'],3) for j in range(4)],[(k,round(np.nanmin(x),2),round(np.nanmax(x),2)) for k,x in tab.items() if k in 't thr pitch yaw gyro h up acc V A mode fs xy z valid warn'.split()])
 print('events',[(k,t[j].round(2)) for k,x in [('kill',a('kill')),('armed',a('armed')),('th',tab['thr']>10)] for j in np.where(np.diff(x))[0]],'peak acc',t[ac.argmax()]);print([m.message for m in u.logged_messages][:6])
for i in range(12,18):review(i)
