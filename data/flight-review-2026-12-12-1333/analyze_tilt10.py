"""Compare equal-input 10-degree SITL experiments; simulator ground truth only."""
import json, math
from pathlib import Path
import numpy as np
from pyulog import ULog
from scipy.spatial.transform import Rotation

p=Path(__file__).resolve().parent
result={}
for case in ('baseline_530','forward10_vertical_allocator','forward10_vertical_high','forward10_tilt_high','forward10_vertical_530','forward10_tilt_530'):
    path=p/f'gazebo-yaw-{case}.ulg'
    if not path.exists(): continue
    u=ULog(str(path)); d={v.name:v.data for v in u.data_list if v.multi_id==0}
    rc=d['manual_control_setpoint']; indices=np.flatnonzero((rc['valid']>0)&(rc['yaw']>0.3)&(rc['throttle']>-0.2))
    if not len(indices): result[case]={'status':'no confirmed input'}; continue
    start=int(rc['timestamp'][indices[0]]); end=min(start+700_000,int(rc['timestamp'][indices[-1]]))
    def values(topic,key):
        x=d[topic]; mask=(x['timestamp']>=start)&(x['timestamp']<=end); return x[key][mask]
    gt=d['vehicle_local_position_groundtruth']; m=(gt['timestamp']>=start)&(gt['timestamp']<=end)
    vxy=np.hypot(gt['vx'][m],gt['vy'][m]); height=-(gt['z'][m]-gt['z'][0]);
    att=d['vehicle_attitude_groundtruth']; m2=(att['timestamp']>=start)&(att['timestamp']<=end)
    quat=np.column_stack([att[f'q[{i}]'][m2] for i in (1,2,3,0)])
    pitch=Rotation.from_quat(quat).as_euler('xyz',degrees=True)[:,1]
    motor=[float(np.nanmedian(values('actuator_motors',f'control[{i}]'))) for i in range(4)]
    ach=values('control_allocator_status','torque_setpoint_achieved')
    modes=values('vehicle_status','nav_state')
    result[case]={'window_s_from_log_start':[(start-u.start_timestamp)/1e6,(end-u.start_timestamp)/1e6],
      'nav_states_seen':sorted(set(int(x) for x in modes)),
      'input_yaw_median':float(np.median(values('manual_control_setpoint','yaw'))),
      'target_yaw_deg_s':float(np.median(values('vehicle_rates_setpoint','yaw'))*180/math.pi),
      'gyro_yaw_deg_s':float(np.median(values('vehicle_angular_velocity','xyz[2]'))*180/math.pi),
      'groundtruth_height_m_median':float(np.median(height)), 'groundtruth_height_m_max':float(np.max(height)),
      'groundtruth_horizontal_speed_m_s_median':float(np.median(vxy)),
      'groundtruth_pitch_deg_median':float(np.median(pitch)), 'motor_medians':motor,
      'allocator_torque_not_achieved_fraction':float(np.mean(ach==0)) if len(ach) else None,
      'allocator_rotor_axes':[[float(u.initial_parameters[f'CA_ROTOR{i}_A{a}']) for a in 'XYZ'] for i in range(4)]}
(p/'gazebo-tilt10-comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
