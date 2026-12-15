"""Build isolated, hypothetical Gazebo models; never alter the project model."""
from pathlib import Path
import shutil
base=Path(__file__).resolve().parent
src=base.parents[1]/'sim/gazebo/models/qav250'
original=(src/'model.sdf').read_text()
for case in ('weak_m2','uniform_forward5','uniform_forward10'):
    out=base/'yaw-models'/case/'qav250'
    out.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src/'model.config',out/'model.config')
    text=original
    if case=='weak_m2':
        anchor='<jointName>rotor_1_joint</jointName>'
        first,rest=text.split(anchor,1)
        rest=rest.replace('<motorConstant>1.3007e-06</motorConstant>','<motorConstant>6.5035e-07</motorConstant>',1)
        text=first+anchor+rest
    else:
        for xy in ('0.0884 -0.0884','-0.0884 0.0884','0.0884 0.0884','-0.0884 -0.0884'):
            old=f'<pose>{xy} 0.005 0 0 0</pose>'
            assert text.count(old)==1
            angle='0.17453293' if case=='uniform_forward10' else '0.08726646'
            text=text.replace(old,f'<pose>{xy} 0.005 0 {angle} 0</pose>')
    (out/'model.sdf').write_text(text)
    print(case,out)
