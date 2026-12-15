from pyulog import ULog
import numpy as np
u=ULog('log_13.ulg')
for d in u.data_list:
 if d.multi_id==0 and d.name in 'manual_control_setpoint actuator_motors vehicle_attitude vehicle_rates_setpoint vehicle_local_position vehicle_acceleration vehicle_status control_allocator_status vehicle_land_detected actuator_armed battery_status vehicle_attitude_setpoint'.split():print(d.name,*d.data.keys())
print([d.name for d in u.data_list if 'esc_' in d.name])
