from pathlib import Path
from pyulog import ULog
import numpy as np,csv
def filt(t,x,tau):
 y=x.astype(float).copy()
 for i,dt in enumerate(np.diff(t),1):y[i]=y[i-1]+dt/(dt+tau)*(x[i]-y[i-1])
 return y
taus=[0,.05,.1,.2,.3,.5,1.]
rows=[];fs=[]
for i in range(8,18):
 p=next(Path('../../flight-review-2026-12-12-1333').glob(f'log_{i}_*.ulg')) if i<12 else Path(f'../log_{i}.ulg')
 u=ULog(str(p));d=lambda n:u.get_dataset(n).data
 b=d('battery_status'); x=b['voltage_v'];t=b['timestamp'].astype(float)/1e6
 lim=u.initial_parameters['BAT1_N_CELLS']*u.initial_parameters['BAT1_V_CHARGED']*1.05
 for tau in taus:
  y=filt(t,x,tau)
  fs.append([i,tau,len(x),sum(y>lim),min(y),max(y),max(y-x),np.median(np.diff(t))])
 a=d('vehicle_air_data');l=d('vehicle_local_position');e=d('estimator_event_flags');s=d('estimator_status_flags')
 rows.append([i,a['calibration_count'][0],u.initial_parameters['CAL_BARO0_OFF'],round(float(np.ptp(a['baro_alt_meter'])),2),int(np.ptp(l['z_reset_counter'])),max(e['reset_hgt_to_gps']),max(s['cs_baro_fault']),max(d('sensor_baro')['error_count']),max(s['cs_gps_hgt']),min(s['cs_gps_hgt']),round(float(np.ptp(l['z'])),2)])
print(*rows,sep='\n')
for name,header,data in [('power','id,tau,samples,above,min,max,max_hidden_dip,median_dt',fs),('pressure','id,cal_count,offset_pa,baro_span_m,z_resets,reset_gps,baro_fault,errors,gps_max,gps_min,z_span_m',rows)]:
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(header.split(','));w.writerows(data)
for tau in taus:
 for lo,hi in [(8,12),(12,18)]:
  q=np.array([r for r in fs if r[1]==tau and lo<=r[0]<hi])
  print(lo,tau,int(sum(q[:,3])),np.round([min(q[:,4]),max(q[:,5]),max(q[:,6])],3))
