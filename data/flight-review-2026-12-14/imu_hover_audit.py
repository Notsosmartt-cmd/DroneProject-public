from info import *
for i in range(18,35):
 n,b,u=load(i); off={'Fourth':-99.75,'Fifth':-27.9,'Sixth':-53.65}[n]; k=b.t[b.kill>0][0]; t0=u.start_timestamp/1e6
 if not any(d.name=='hover_thrust_estimate' for d in u.data_list): print(i,'no hover estimator logged'); continue
 h=u.get_dataset('hover_thrust_estimate').data; t=h['timestamp']/1e6-t0; ok=(t>=0)&(t<k); valid=h['valid'][ok]>0
 print(i,'hover valid',round(valid.mean(),2) if len(valid) else None,'est',round(float(np.median(h['hover_thrust'][ok][valid])),3) if valid.any() else None,end=' ')
 for j in (0,1):
  d=u.get_dataset('estimator_local_position',j).data;t=d['timestamp']/1e6-t0;sel=(t>1)&(t<k);print('ekf',j,'vz mean',round(float(np.mean(d['vz'][sel])),3),end='; ')
 print()

