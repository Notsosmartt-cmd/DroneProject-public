from metrics import read
import numpy as np,sys
from pyulog import ULog
name=sys.argv[1];read(name)
b=np.genfromtxt(name+'.csv',delimiter=',',names=True).view(np.recarray);z=b[-100:]
print('last mean height, distance, pitch, motor',*[round(float(np.mean(getattr(z,x))),3) for x in ('h','dist','p','motor')]);print('peak height,distance',round(max(b.h),3),round(max(b.dist),3))
print('target',ULog(name+'.ulg').initial_parameters.get('MIS_TAKEOFF_ALT'))
