from show import *
from pyulog import ULog
u=ULog('log_13.ulg')
d=u.get_dataset('vehicle_acceleration').data
t=(d['timestamp'].astype(float)-u.start_timestamp)*1e-6
for j in np.arange(1.8,4.8,.2):
 x,y,z=[np.mean(d[f'xyz[{k}]'][(t>=j)&(t<j+.2)]) for k in range(3)]
 p=np.deg2rad(np.mean(a.p[(a.t>=j)&(a.t<j+.2)]))
 print('%.1f body %.1f %.1f %.1f angle %.1f horiz %.2f vert %.2f'%(j,x,y,z,np.rad2deg(np.arctan2(x,-z)),x*np.cos(p)+z*np.sin(p),x*np.sin(p)-z*np.cos(p)-9.81))
for i in range(12,18):
 b=load(i);u=ULog(f'log_{i}.ulg')
 mask=(b.kill==0)&(b.armed>0)
 print(i,b.thr[mask].max(),b.V[mask].min(),b.V[mask].max(),[round((m.timestamp-u.start_timestamp)/1e6,3) for m in u.logged_messages if 'over voltage' in m.message],[(j.t,j.ys,j.gyro,j.p,j.roll,j.pitch,j.torque) for j in b[mask&(abs(b.gyro)>80)][::5]][:5])
 print('rot',[(u.initial_parameters.get(f'CA_ROTOR{k}_AY'),round(u.initial_parameters.get(f'CA_ROTOR{k}_AZ'),3)) for k in range(4)])
