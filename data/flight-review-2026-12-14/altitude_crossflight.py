from info import *
from scipy.integrate import trapezoid
import csv
with open('altitude_crossflight.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['log','start_s','end_s','duration_s','height_change_m','integrated_vz_m','difference_m','mean_throttle_pct','mean_vz_ekf0_down','mean_vz_ekf1_down'])
 for i in range(18,35):
  n,b,u=load(i); kill=b.t[b.kill>0][0]; t0=u.start_timestamp/1e6
  for start in np.arange(2,max(2,kill-2),1):
   end=start+2
   if end>kill: continue
   z=(b.t>=start)&(b.t<=end)
   if z.sum()<20: continue
   a=b[z];dh=a.h[-1]-a.h[0];iv=trapezoid(a.up,a.t)
   vals=[]
   for j in (0,1):
    try:
     d=u.get_dataset('estimator_local_position',j).data;t=d['timestamp']/1e6-t0; sel=(t>=start)&(t<=end); vals.append(round(float(np.mean(d['vz'][sel])),3) if sel.any() else '')
    except IndexError:vals.append('')
   w.writerow([i,round(start,2),round(end,2),2,round(dh,3),round(iv,3),round(dh-iv,3),round(float(a.thr.mean()),1),*vals])
  rows=[]
  for start in np.arange(2,max(2,kill-2),1):
   z=(b.t>=start)&(b.t<=start+2)
   if z.sum()>20:rows.append((abs((b.h[z][-1]-b.h[z][0])-trapezoid(b.up[z],b.t[z])),start))
  if rows:print(i,tuple(round(x,3) for x in max(rows)))
