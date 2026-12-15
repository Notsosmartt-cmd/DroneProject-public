"""Offline SecondManualFlight audit. Optional argument is a QGC parameter export to compare.
No serial or network operations. A matching file does not establish flight readiness.
"""
import json, sys, math, re
from pathlib import Path
from pyulog import ULog
import numpy as np
from scipy.spatial.transform import Rotation

folder = Path(__file__).resolve().parent
keys = re.compile(r'^(SENS_BOARD_|CAL_(ACC|GYRO|MAG)[01]_(ROT|ID|PRIO)$|SENS_MAG_AUTOROT|EKF2_IMU_POS_|CA_ROTOR[0-3]_(P[XYZ]|A[XYZ]|KM)$|CA_ROTOR_COUNT|PWM_AUX_FUNC[1-4]$|RC[1-4]_|RC_MAP_(ROLL|PITCH|YAW|THROTTLE|ARM_SW|KILL_SW|FLTMODE)$|MC_(ROLL|PITCH|YAW)|MPC_THR_HOVER|BAT1_(A_PER_V|N_CELLS|V_DIV)$|SYS_AUTOSTART)')
def diff(base, incoming):
    return {k:[v,incoming.get(k)] for k,v in base.items()
            if k not in incoming or not math.isclose(v,incoming[k],abs_tol=1e-6,rel_tol=1e-7)}
def read_export(path):
    out = {}
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        cols = line.split()
        if len(cols) >= 5 and not line.lstrip().startswith('#') and cols[1]=='1':
            out[cols[2]] = float(cols[3])
    if not out: raise ValueError('No component 1 data in '+path.name)
    return out

def inspect(u):
    p = u.initial_parameters
    d = {x.name:x.data for x in u.data_list if x.multi_id==0}
    def t(name): return (d[name]['timestamp'].astype(float)-u.start_timestamp)/1e6
    q = np.column_stack([d['vehicle_attitude'][f'q[{i}]'] for i in (1,2,3,0)])
    ta = t('vehicle_attitude')
    pose = Rotation.from_quat(q[(ta>=0)&(ta<1)]).as_euler('xyz',degrees=True)
    mag = d['estimator_aid_src_mag']
    flags = d['estimator_status_flags']
    tm = t('estimator_status_flags')
    low = tm[(flags['cs_mag_heading_consistent']==0)&(tm>=0)]
    # Check the logged configuration against the previously documented QAV250 layout.
    corners = [[int(np.sign(p[f'CA_ROTOR{j}_{f}'])) for f in ['PX','PY','KM']] for j in range(4)]
    expected = [[1,1,1],[-1,-1,1],[1,-1,-1],[-1,1,-1]]
    imu_ids = {(x.name,x.multi_id):int(x.data['device_id'][0]) for x in u.data_list
               if x.name in ('sensor_accel','sensor_gyro') and x.multi_id<2}
    checks = {
        'upright_rear_arrow_setting':p['SENS_BOARD_ROT']==4,
        'internal_rotations':all(p[f'CAL_{s}{i}_ROT']==-1 for i in (0,1) for s in ('ACC','GYRO')),
        'imu_calibration_ids_recorded':all(set(int(p[f'CAL_{s}{i}_ID']) for i in (0,1))==
              {v for (k,j),v in imu_ids.items() if k==name} for s,name in [('ACC','sensor_accel'),('GYRO','sensor_gyro')]),
        'mag0_matches_published_sensor':bool(np.all(d['vehicle_magnetometer']['device_id']==p['CAL_MAG0_ID'])),
        'rotor_corner_and_torque_signs':p['CA_ROTOR_COUNT']==4 and corners==expected,
        'motors_point_up':all([p[f'CA_ROTOR{i}_A{a}'] for a in 'XYZ']==[0,0,-1] for i in range(4)),
        'aux_map_matches_construction':[p[f'PWM_AUX_FUNC{i}'] for i in range(1,5)]==[104,101,102,103],
        'radio_axis_order':[p['RC_MAP_'+axis] for axis in ('ROLL','PITCH','THROTTLE','YAW')]==[1,2,3,4],
    }
    return dict(config_checks=checks, roll_pitch_first_second_deg=np.median(pose[:,:2],axis=0).round(3).tolist(),
        mag_rejected_s=t('estimator_aid_src_mag')[mag['innovation_rejected'].astype(bool)].round(4).tolist(),
        mag_fault_seen=bool(flags['cs_mag_fault'].any()),first_heading_consistency_false_s=round(float(low[0]),4) if len(low) else None,
        ch4_range=[int(f(d['input_rc']['values[3]'])) for f in (min,max)],
        ch4_above_configured_max=int(sum(d['input_rc']['values[3]']>p['RC4_MAX'])),
        changes_in_log=len(u.changed_parameters),boot_us=int(u.start_timestamp))
def main():
    records = {}
    for i in range(8,12):
        path, = folder.glob(f'log_{i}_*.ulg')
        u = ULog(str(path))
        if i==8: base = {k:v for k,v in u.initial_parameters.items() if keys.search(k)}
        row = inspect(u)
        row['delta_vs_log8'] = diff(base,u.initial_parameters)
        records[path.name]=row
    out = dict(parameters=base,logs=records)
    if len(sys.argv)>1:
        out['export_delta_old_new_or_null_if_missing']=diff(base,read_export(Path(sys.argv[1])))
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__ == '__main__': main()
