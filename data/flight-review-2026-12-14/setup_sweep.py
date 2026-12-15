from pathlib import Path
import shutil
root=Path('.')
base=Path('../../sim/gazebo/variants/qav250_flight13/qav250')
for name,mass,factor,lag in [('light',.56,1,1),('heavy',.76,1,1),('weak',.66,.8,2)]:
 d=root/('sweep_'+name);d.mkdir(exist_ok=True)
 for p in Path('test1.5').iterdir():
  if p.name in ['run.sh','drive.py','metrics.py','match.sh','controls.csv','score.py']:shutil.copy(p,d/p.name)
 model=d/'model'/'qav250';shutil.copytree(base,model,dirs_exist_ok=True)
 p=model/'model.sdf';s=p.read_text().replace('<mass>0.66</mass>',f'<mass>{mass}</mass>').replace('1.925036e-06',str(1.925036e-6*factor)).replace('<timeConstantUp>0.0125</timeConstantUp>',f'<timeConstantUp>{.0125*lag}</timeConstantUp>').replace('<timeConstantDown>0.025</timeConstantDown>',f'<timeConstantDown>{.025*lag}</timeConstantDown>');p.write_text(s,newline='\n')
 p=d/'run.sh';s=p.read_text().replace('export YAW_MODEL_DIR=/mnt/g/DroneProject/sim/gazebo/variants/qav250_flight13','export YAW_MODEL_DIR="$PWD/model"').replace('hover34_$CASE','sweep_$CASE');p.write_text(s,newline='\n')
