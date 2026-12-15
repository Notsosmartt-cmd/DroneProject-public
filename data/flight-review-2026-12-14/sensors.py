from info import *
for i in [23,26,27,28,30,31,32,33,34]:
 n,b,u=load(i);off=dict(Fourth=-99.75,Fifth=-27.9,Sixth=-53.65)[n]; t0=u.start_timestamp/1e6+off
 def get(topic,key,ins=0):
  d=u.get_dataset(topic,ins).data
  return np.interp(b.t+t0,d['timestamp']/1e6+off,d[key])
 k=b.t[b.kill>0][0]
 sel=get('estimator_selector_status','primary_instance')
 p=int(sel[0]); bar=get('vehicle_air_data','baro_alt_meter')
 clip=sum(get('vehicle_imu_status',f'accel_clipping[{j}]',m) for j in range(3) for m in range(2))
 ratio=get('estimator_aid_src_baro_hgt','test_ratio',p)
 pwm=get('actuator_outputs','output[0]',1)
 mask=b.t<k
 print(i,'est',np.unique(sel),'clip',round(max(clip[mask])-clip[0]),'baro test max',round(max(ratio[mask]),3),'xy',np.unique(b.xy),'mah',b.mah[0],b.mah[mask][-1],'kill',[(round(m.timestamp/1e6+off,2),m.message[12:21]) for m in u.logged_messages if 'Kill ' in m.message and 'commander' in m.message])
 if i==34:
  for x,y in [(110,120),(111,124),(120,132)]:
   z=(b.t+t0>=x)&(b.t+t0<y)
   print(x,y,'thr med max',np.median(b.thr[z]),max(b.thr[z]),'Delta baro h integral up cmd, % sp climb',*[round(v,3) for v in [np.diff(bar[z][[0,-1]])[0],np.diff(b.h[z][[0,-1]])[0],sum(b.up[z])*.02,-sum(b.vzsp[z])*.02,np.mean(b.vzsp[z]<-.02)]])
  print('t pwm roll acc thr kill')
  for l in np.where((b.t+t0>132)&(b.t+t0<134.2))[0][::5]:print(round(b.t[l]+t0,2),round(pwm[l]),round(b.r[l]),round(b.acc[l]),round(b.thr[l]),int(b.kill[l]))
  print([key for key in u.get_dataset('estimator_status_flags').data if 'gnss' in key or 'baro' in key])
