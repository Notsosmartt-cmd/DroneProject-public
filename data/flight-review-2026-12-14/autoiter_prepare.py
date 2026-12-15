from pathlib import Path
import shutil
root=Path('.')
for name,source in [('slow','test1.5'),('slow_heavy','sweep_heavy'),('slow_weak','sweep_weak')]:
 p=root/('autoiter_'+name);p.mkdir(exist_ok=True)
 for f in ['run.sh','drive.py','match.sh','metrics.py','controls.csv']:shutil.copy(root/source/f,p/f)
 if (root/source/'model').exists():shutil.copytree(root/source/'model',p/'model',dirs_exist_ok=True)
 with (p/'match.sh').open('a') as f:f.write('\nexport PX4_PARAM_MPC_TKO_SPEED=0.5\nexport PX4_PARAM_MPC_XY_VEL_MAX=0.5\n')
