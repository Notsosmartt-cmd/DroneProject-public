from pyulog import ULog
import numpy as np
u=ULog('../log_13.ulg')
for d in u.data_list:
 if d.name in ['estimator_status_flags','estimator_selector_status','estimator_event_flags','vehicle_air_data','vehicle_gps_position','vehicle_local_position','estimator_local_position','sensor_baro','estimator_aid_src_gnss_hgt','estimator_aid_src_baro_hgt']:
  t=(d.data['timestamp'].astype(float)-u.start_timestamp)/1e6
  print(d.name,d.multi_id,len(t))
  for k,x in d.data.items():
   if k in 'baro_alt_meter calibration_count error_count pressure z_reset_counter delta_z z primary_instance instances_available fix_type epv altitude_msl_m cs_baro_hgt cs_gps_hgt cs_gnss_hgt cs_gps cs_gnss_pos cs_baro_fault fused innovation_rejected observation innovation test_ratio'.split() or ('event_flags' in d.name and np.any(x) and 'timestamp' not in k):
    if len(np.unique(x))<9: print(k,[(round(t[j],2),x[j].item()) for j in np.r_[0,np.flatnonzero(np.diff(x))+1][:6]])
    else: print(k,np.round(np.interp([0,3.3,3.7,3.8,4,5,10],t,x),2))
