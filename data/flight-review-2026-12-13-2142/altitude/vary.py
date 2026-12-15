from pathlib import Path
import shutil
original=Path('../../../sim/gazebo/variants/qav250_flight13/qav250')
for n in [120,130]:
 out=Path(str(n))/'qav250';out.mkdir(exist_ok=True,parents=True)
 shutil.copy(original/'model.config',out)
 (out/'model.sdf').write_text((original/'model.sdf').read_text().replace('1.925036e-06',str(1.3007e-6*n/100)))
