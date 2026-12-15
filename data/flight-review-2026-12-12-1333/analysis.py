"""Offline only. Run from the project flight_evidence venv. Audio is 24 kHz mono PCM."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv
import json
from scipy.io import wavfile
from scipy.integrate import cumulative_trapezoid as integrate
from scipy.spatial.transform import Slerp
from datetime import datetime,timezone
from pathlib import Path
from pyulog import ULog
import numpy as np

p=Path(__file__).resolve().parent
fs,wave=wavfile.read(p/'audio.wav')
assert fs==24000
wave=wave.astype(float)/32768
rms=np.sqrt(np.mean(wave[:len(wave)//120*120].reshape(-1,120)**2,axis=1))
at=(np.arange(len(rms))+.5)*.005
def peak(lo,hi,tx,yy):
 ix=np.flatnonzero((tx>=lo)&(tx<hi))
 return tx[ix[np.argmax(yy[ix])]]
hit=peak(117.4,117.6,at,rms)
print('Audio peak',hit)
hit=at[(at>=117.4)&(at<117.6)&(rms>.18)][0] # first strong 5 ms bin, before peak
print('Audio onset',hit)
ulogs=[ULog(str(next(p.glob(f'log_{i}_*.ulg')))) for i in range(8,12)]
u11=ulogs[-1]
def normacc(d):
 return np.linalg.norm([d[f'accelerometer_m_s2[{j}]'] for j in range(3)],axis=0)
acc=u11.get_dataset('sensor_combined').data
shock=acc['timestamp'][np.argmax(normacc(acc))]*1e-6
origin=round(hit-(shock-u11.start_timestamp*1e-6),2)
assert abs(origin-112.03)<.011
origin=112.03 # adopted rounded anchor
plt.rcParams.update({'figure.facecolor':'#fbfbf8','axes.facecolor':'#fbfbf8','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':'#253950','xtick.color':'#465567','ytick.color':'#465567','axes.titlesize':12,'font.size':10,'legend.frameon':False})
blue,red,teal,gold='#2759bd','#c53936','#007b73','#c47d00'
colors=[blue,red,teal,gold]
fig,axes=plt.subplots(4,4,figsize=(15,8.5),sharex='col',sharey='row')
fig.subplots_adjust(hspace=.15,wspace=.1,left=.075,bottom=.12,top=.86,right=.98)
fig.suptitle('Four attempts   /   Radio input, yaw response, motor requests and battery',x=.055,ha='left',y=.977,fontsize=19,fontweight='bold',color='#19344a')
fig.text(.056,.922,'Time in the movie, from log start until each kill command. Each column has its own time scale. Shading marks the spin and the climb.',color='#455976',fontsize=11)
native=open(p/'aligned.csv','w',newline='')
wr=csv.writer(native)
wr.writerow(['log','movie_s','since_log_start_s','px4_boot_us','signal','value'])
sync=[]
replay=[]
for i,u in enumerate(ulogs,8):
 d={x.name:x.data for x in u.data_list if x.multi_id==0}
 t0=int(u.start_timestamp)
 def t(k):return (d[k]['timestamp'].astype(float)-t0)/1e6
 ktime=next((int(m.timestamp)-t0)/1e6 for m in u.logged_messages if 'Kill engaged' in m.message)
 def val(k,f,x):return np.interp(x,t(k),d[k][f])
 def s(k,f):return d[k][f].astype(float)
 from scipy.spatial.transform import Rotation
 att='vehicle_attitude';rc='manual_control_setpoint';b='battery_status';l='vehicle_local_position';m='actuator_motors'
 y,pit,roll=Rotation.from_quat(np.array([s(att,'q[%s]'%a) for a in [1,2,3,0]]).T).as_euler('ZYX',degrees=True).T

 off=origin+(t0-int(u11.start_timestamp))*1e-6
 arm=(int(d['vehicle_status']['armed_time'][0])-t0)*1e-6
 g=d.get('vehicle_gps_position',d.get('sensor_gps'))
 utc=np.median((g['time_utc_usec'].astype(float)-g['timestamp'].astype(float)+t0)/1e6)
 tone=[]
 for ts in np.arange(off+arm-.25,off+arm+.4,.01):
  n=round(ts*fs)
  seg=wave[n:n+1200]*np.hanning(1200)
  fft=abs(np.fft.rfft(seg))
  tone.append([ts,fft[136:139].max(),np.argmax(fft)*20])
 onset=next((ts for ts,amp,hz in tone if 2720<=hz<=2760 and amp>max(v[1] for v in tone)*.15),None)
 sync.append([i,t0,datetime.fromtimestamp(utc,timezone.utc).isoformat(),round(off,6),round(off+arm,4),round(onset,3) if onset else '',round(off+ktime,4),len(u.dropouts)])
 print(sync[-1])
 axescol=axes[:,i-8]
 thrust='vehicle_thrust_setpoint'
 rate='vehicle_rates_setpoint'
 gy='vehicle_angular_velocity'
 imu='sensor_combined'
 pwm=u.get_dataset('actuator_outputs',1).data
 d['pwm']=pwm
 def store(key,values,label):
  for ts,x,v in zip(d[key]['timestamp'],t(key),values):
   wr.writerow([i,round(off+x,6),round(x,6),ts,label,round(v,6)])
 signals=[(rc,(1+s(rc,'throttle'))*50,'throttle_pct'),(rc,s(rc,'yaw')*100,'yaw_pct'),(thrust,-100*s(thrust,'xyz[2]'),'collective_pct'),(rate,np.degrees(s(rate,'yaw')),'yaw_req_deg_s'),(gy,np.degrees(s(gy,'xyz[2]')),'gyro_z_deg_s')]
 signals += [(m,s(m,f'control[{j}]')*100,f'M{j+1}_pct') for j in range(4)]
 signals += [(b,s(b,'voltage_v'),'pack_V'),(b,s(b,'current_a'),'pack_A'),(imu,normacc(d[imu]),'acc_norm_m_s2'),(att,roll,'roll_deg'),(att,pit,'pitch_deg'),(l,-s(l,'vz'),'vz_up_m_s'),(l,s(l,'z')[0]-s(l,'z'),'local_up_m'),(rc,s(rc,'roll')*100,'roll_pct'),(rc,s(rc,'pitch')*100,'pitch_pct')]
 signals += [('pwm',s('pwm',f'output[{j}]'),f'M{k+1}_pwm_us') for k,j in enumerate([1,2,3,0])]
 signals += [('input_rc',s('input_rc',f'values[{k}]'),f'CH{k+1}') for k in range(4)]
 for k,fields in [('control_allocator_status',['torque_setpoint_achieved','thrust_setpoint_achieved','unallocated_torque[2]']),('vehicle_land_detected',['landed','ground_contact']),(l,['xy_valid','v_xy_valid','dist_bottom_valid','z_valid']),('vehicle_status',['failsafe','nav_state']),('input_rc',['rc_lost']),(b,['faults'])]:
  signals.extend((k,s(k,f),f) for f in fields)
 for key,values,label in signals: store(key,values,label)
 # Preserve native samples until kill. Display the last observed sample, never a fictional synchronized measurement.
 movie={'id':i,'start':off+arm,'end':off+ktime}
 for key,values,label in signals[:15]:
  movie[label]=[[round(float(off+x),5),round(float(v),3)] for x,v in zip(t(key),values) if -.4<=x<=ktime and np.isfinite(v)]
 replay.append(movie)
 def plot(ax,n,c,label,lo=0,hi=ktime,**opts):
  key,values,_=signals[n]
  tx=t(key)
  mask=(tx>=lo)&(tx<=hi)
  ax.plot(tx[mask]+off,values[mask],color=c,label=label,lw=1.55,**opts)
 for ax in axescol:
  ax.set_xlim(off,off+ktime)
  ax.grid(color='#dbe0e0',lw=.65)
  if i==8:ax.axvspan(off+8.5,off+15.5,color=gold,alpha=.1)
  if i==11:ax.axvspan(off+4.2,off+4.78,color=teal,alpha=.12)
 axescol[0].set_title(f'LOG {i}     /     '+['Spin','Slide','Approach','Lift and fall'][i-8],loc='left',weight='bold',color='#19344a')
 for a,n,c,label in [(0,0,blue,'Throttle'),(0,1,gold,'Yaw'),(1,3,blue,'Target'),(1,4,red,'Gyro Z'),(3,9,teal,'Voltage')]:
  plot(axescol[a],n,c,label)
 for k in range(4):plot(axescol[2],5+k,colors[k],f'M{k+1}')
 if i==8:
  for ax,yl in zip(axescol,['Radio (%)','Yaw (°/s)','Motor (%)','Pack (V)']):ax.set_ylabel(yl)
  for ax in axescol[:3]:ax.legend(loc='lower left',ncol=4,fontsize=8,handlelength=1,columnspacing=.8,bbox_to_anchor=(0,-.04))
 for ax,lim in zip(axescol,[(-34,108),(-420,390),(-32,108),(10.6,13.3)]):ax.set_ylim(*lim)
 for a in axescol[:3]:a.axhline(0,lw=.6,color='#95a2aa')
 if i==11:
  tx=t(imu)
  rot=Rotation.from_quat(np.array([s(att,f'q[{j}]') for j in (1,2,3,0)]).T)
  accbody=np.stack([s(imu,f'accelerometer_m_s2[{j}]') for j in range(3)],axis=1)
  up=-Slerp(t(att),rot)(np.clip(tx,t(att)[0],t(att)[-1])).apply(accbody)[:,2]-9.80665
  with open(p/'height-sensitivity.csv','w',newline='') as f:
   w=csv.writer(f);w.writerow(['start_log_s','video_s','integrated_up_m_s','integrated_up_m'])
   for start in (3.5,3.75,3.9,4,4.2):
    mask=(tx>=start)&(tx<5.45)
    ts=tx[mask];speed=integrate(up[mask],ts,initial=0);h=integrate(speed,ts,initial=0)
    print('start, height, peak time, end height',start,h.max(),ts[h.argmax()]+off,h[-1])
    w.writerows(zip([start]*len(ts),ts+off,speed,h))
  fig2,aa=plt.subplots(6,1,figsize=(12,10),sharex=True)
  fig2.subplots_adjust(hspace=.17,left=.105,right=.97,top=.873,bottom=.08)
  fig2.suptitle('Log 11   /   Lift, throttle reduction, recovery request and impact',x=.05,ha='left',y=.978,fontsize=18,fontweight='bold',color='#19344a')
  fig2.text(.05,.924,'Green = climb window      •      Amber = minimum collective      •      Red line = main shock      •      Dotted line = kill',color='#455976',fontsize=11)
  for a,ax in enumerate(aa):
   ax.set_xlim(115.55,118.62)
   ax.grid(color='#dbe0e0',lw=.65)
   ax.axvspan(off+4.2,off+4.78,color=teal,alpha=.10)
   ax.axvspan(off+4.892,off+5.231,color=gold,alpha=.18)
   ax.axvline(off+5.455504,color=red,lw=1.3)
   ax.axvline(off+ktime,color='#2a3749',ls=':')
   ax.set_ylabel(['Command (%)','Motor (%)','Current (A)','Up (m/s)','IMU (m/s²)','Audio RMS'][a])
  for a,n,c,name in [(0,0,blue,'Throttle samples'),(0,2,red,'Collective'),(1,5,blue,'M1'),(1,6,red,'M2'),(1,7,teal,'M3'),(1,8,gold,'M4'),(2,10,teal,'Pack reading'),(3,14,blue,'PX4 vertical speed'),(4,11,teal,'Acceleration magnitude')]:
   plot(aa[a],n,c,name,3.4,ktime,**({'marker':'o','ms':4,'linestyle':'none'} if n==0 else {}))
  aa[3].axhline(0,color='#8493a4',lw=.8)
  pick=(at>115.4)&(at<118.65)
  aa[5].fill_between(at[pick],0,rms[pick],color='#34435d')
  for ax in aa[:5]:ax.legend(loc='upper left',ncol=4,fontsize=9,frameon=True,facecolor='white',edgecolor='none',framealpha=.8)
  aa[5].set_xlabel('Seconds from start of SecondManualFlight.MOV')
  fig2.savefig(p/'final.png',dpi=140)
native.close()
(p/'replay.js').write_text('const logs='+json.dumps(replay,separators=(',',':'))+';',encoding='utf8')
with open(p/'sync.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['log','boot_start_us','gnss_utc_start','video_start_s','video_arm_s','tone_window_start_s','video_kill_s','ulog_dropouts']);w.writerows(sync)
fig.text(.076,.035,'Motor values are normalized commands. No per-motor speed or thrust was measured. The charts end at kill, before delayed disarm.',color='#455976',fontsize=11)
fig.savefig(p/'overview.png',dpi=130)
