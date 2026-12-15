from pathlib import Path
import numpy as np,csv
from pyulog import ULog
from scipy.spatial.transform import Rotation
import matplotlib.pyplot as plt
fig,axes=plt.subplots(2,2,figsize=(12,7.5))
fig.suptitle('Altitude tests   /   Recorded sensors and simulated flight',x=.07,ha='left',y=.98,fontsize=17)
a,b,c,d=axes.flat
u=ULog('../log_13.ulg')
for n,k,axis in [('battery_status','voltage_v',a),('vehicle_local_position','z',b)]:
 v=u.get_dataset(n).data;t=(v['timestamp'].astype(float)-u.start_timestamp)/1e6;x=v[k]
 if axis is a:
  y=x.astype(float).copy()
  for i,dt in enumerate(np.diff(t),1):y[i]=y[i-1]+dt/(dt+.2)*(x[i]-y[i-1])
  a.plot(t,x,color='#8a9db1',label='Logged');a.plot(t,y,color='#036177',label='0.20 s replay');a.axhline(12.7575,color='#bc530c',ls=':',label='Fault threshold')
 else:
  b.plot(t,-x+x[0],label='Estimated local height',color='#036177')
  b.axvline(3.50,ls='--',color='#444',label='Impact');b.axvline(3.74,color='#bc530c',label='GPS reset')
  b.set_xlim(2,6);b.set_ylim(-1,0.65)
with open('altitude.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case hgt_ref GPS_start reset_hgt_to_gps armed_z_resets peak_height dist_at_4.5 dist_at_6 dist_at_9.8 pitch_at_6'.split())
 for file in sorted(Path('.').glob('alt*.ulg')):
  u=ULog(str(file));get=lambda n:u.get_dataset(n).data
  ar=get('actuator_armed');t0=ar['timestamp'][ar['armed']>0][0]/1e6
  time=lambda x:x['timestamp'].astype(float)/1e6-t0
  e=get('estimator_event_flags');l=get('vehicle_local_position');x=get('vehicle_local_position_groundtruth');at=get('vehicle_attitude_groundtruth')
  p=Rotation.from_quat(np.stack([at[f'q[{j}]'] for j in [1,2,3,0]],1)).as_euler('xyz',degrees=True)[:,1]
  t=time(x);r=np.hypot(x['x']-x['x'][0],x['y']-x['y'][0]);h=x['z'][0]-x['z']
  gps=time(e)[e['starting_gps_fusion']>0]
  w.writerow([file.stem,u.initial_parameters['EKF2_HGT_REF'],round(gps[0],3) if gps.size else '',max(e['reset_hgt_to_gps']),np.ptp(l['z_reset_counter'][time(l)>=0]),round(max(h),3),*np.round(np.interp([4.5,6,9.8],t,r),3),round(np.interp(6,time(at),p),2)])
  if file.stem in ['altLateGps','altTrimGps']:
   for axis,val in [(c,h),(d,r)]:
    axis.plot(t,val,label='Pitch offset' if 'Trim' in file.stem else 'Centered pitch',color='#036177' if 'Trim' in file.stem else '#bc530c')
    axis.set_xlim(2.5,6)
    axis.set_ylim((0,1.6) if axis is c else (0,11))
for ax,title in zip(axes.flat,['Flight 13   •   pack voltage (V)','Flight 13   •   local height change (m)','Altitude mode   •   simulated height (m)','Altitude mode   •   distance from launch (m)']):
 ax.set_title(title,loc='left',fontsize=12);ax.spines[['right','top']].set_visible(False);ax.legend(fontsize=8);ax.grid(alpha=.16);ax.set_xlabel('Seconds from log start' if ax in [a,b] else 'Seconds from simulated arm')
fig.subplots_adjust(hspace=.44,left=.07,right=.97,top=.88,bottom=.13)
fig.text(.07,.026,'Upper panels use recorded values. Lower panels compare synthetic inputs in the 730 g model. Real drift distance is unknown.',fontsize=10)
fig.savefig('review.png',dpi=145);fig.savefig('small.jpg',dpi=66)
