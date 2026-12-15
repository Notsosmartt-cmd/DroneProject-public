exec(open('sensors.py').read().split('for i in')[0])
for i in range(18,35):
 n,b,u=load(i);off=dict(Fourth=-99.75,Fifth=-27.9,Sixth=-53.65)[n]; t0=u.start_timestamp/1e6+off
 exec('if True:\n'+open('sensors.py').read().split('t0=u.start_timestamp/1e6+off\n')[1].split(" print(i,")[0])
 print(i,'clip',end=' ')
 for m in [0,1]:
  d=u.get_dataset('vehicle_imu_status',m).data
  c=sum(d[f'accel_clipping[{j}]'] for j in range(3)).astype(float)
  times=d['timestamp']/1e6+off
  a=times[1:][(np.diff(c)>0)&(times[1:]<k+t0)]
  print(int(c[times<k+t0][-1]-c[0]),np.round(a[[0,-1]],1) if len(a) else '-',end=' ')
 print('xy',max(b.xy),'shock',round(max(b.acc)), 'bat',round(min(b.V[mask]),2),'bar',round(max(ratio[mask]),2),'warn',max(b.warn[mask]),'mode',np.unique(b.mode),'fs',max(b.fs))
 assert all(abs(u.initial_parameters[key]-val)<.001 for key,val in [('SENS_BOARD_ROT',4),('BAT1_V_FILT',.2),('EKF2_HGT_REF',0),('CA_ROTOR0_AX',.17365)])
 if i==34:
  print([(x,np.unique(get('estimator_status_flags',x))) for x in ['cs_gnss_vel','cs_baro_fault','cs_baro_hgt']])
  print([d.name for d in u.data_list if 'rc' in d.name and 'src' not in d.name])
  for m in [0,1]:
   for x in range(100,133,4):
    ix=(b.t+t0>=x)&(b.t+t0<x+4)
    print(x,round(np.median(get('vehicle_imu_status','accel_vibration_metric',m)[ix]),2),round(np.mean(get('estimator_local_position','vz',m)[ix]),2),end=' / ')
   print()
