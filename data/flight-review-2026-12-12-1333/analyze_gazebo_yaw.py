"""Summarize native ULog signals during positive manual yaw; exploratory SITL only."""
from pathlib import Path
import json, math
import numpy as np
from pyulog import ULog

p=Path(__file__).resolve().parent
out={}
for case in ('baseline','weak_m2','uniform_forward5','forward10_vertical_allocator','forward10_tilt_allocator'):
    file=p/f'gazebo-yaw-{case}.ulg'
    if not file.exists(): continue
    u=ULog(str(file)); datasets={x.name:x.data for x in u.data_list if x.multi_id==0}
    rc=datasets['manual_control_setpoint']; mask=(rc['valid']>0)&(rc['yaw']>0.3)&(rc['throttle']>-0.2)
    idx=np.flatnonzero(mask)
    if len(idx)<3:
        out[case]={'status':'invalid: insufficient confirmed positive-yaw manual samples'}; continue
    t0,t1=rc['timestamp'][idx[0]],rc['timestamp'][idx[-1]]
    row={'status':'observed positive-yaw input','input_window_s':[(int(t0)-u.start_timestamp)/1e6,(int(t1)-u.start_timestamp)/1e6]}
    for name,field,label,mul in [('manual_control_setpoint','yaw','manual_yaw',1),('vehicle_rates_setpoint','yaw','requested_yaw_deg_s',180/math.pi),('vehicle_angular_velocity','xyz[2]','measured_yaw_deg_s',180/math.pi)]:
        d=datasets[name]; sel=(d['timestamp']>=t0)&(d['timestamp']<=t1); vals=np.asarray(d[field][sel],dtype=float)*mul; vals=vals[np.isfinite(vals)]
        row[label]={'n':int(len(vals)),'median':float(np.median(vals)) if len(vals) else None}
    d=datasets['actuator_motors']; sel=(d['timestamp']>=t0)&(d['timestamp']<=t1)
    row['motor_command_medians']=[float(np.nanmedian(d[f'control[{i}]'][sel])) for i in range(4)]
    d=datasets.get('control_allocator_status')
    if d is not None:
        sel=(d['timestamp']>=t0)&(d['timestamp']<=t1); v=d['torque_setpoint_achieved'][sel]; row['torque_unachieved_fraction']=float(np.mean(v==0)) if len(v) else None
    out[case]=row
(p/'gazebo-yaw-comparison-2026-12-13.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
