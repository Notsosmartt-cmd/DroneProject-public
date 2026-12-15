import numpy as np, glob
from pyulog import ULog
from metrics import read
from pathlib import Path
import csv
names=['replay','bias','fit1','bias1','rawMid','biasMid','autoMid','autoMidGain','rawMid2','biasMid2','autoMid2','autoMidGain2']
with open('results.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('case gain heightMax pitchMax peakClimb dist3_5 distMax speedMax last2sPitch last2sDist last2sSpeed last2sHeight firstLift touchdown settle0_2m thrMax'.split())
 for name in names:
  if not Path(name+'.ulg').exists():continue
  read(name)
  u=ULog(name+'.ulg');gain=u.initial_parameters['MPC_XY_VEL_I_ACC']
  b=np.genfromtxt(name+'.csv',delimiter=',',names=True).view(np.recarray)
  flying=np.where(b.h>.03)[0]
  first=b.t[flying[0]] if flying.size else None
  down=np.where((b.h<=.03)&(b.t>first))[0] if first else []
  last=b[-100:]
  outside=b.t[b.dist>.2]
  row=[gain,max(b.h),max(b.p),max(b.up),b.dist[175],max(b.dist),max(b.speed),last.p.mean(),last.dist.mean(),last.speed.mean(),last.h.mean(),first,b.t[down[0]] if len(down) else None,outside[-1] if outside.size else None,max(b.thr)]
  w.writerow([name]+[round(x,3) if x!=None else '' for x in row])
