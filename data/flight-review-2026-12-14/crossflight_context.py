from info import *
import numpy as np
for i in (26,32,34):
 n,b,u=load(i);k=b.t[b.kill>0][0]
 for start in ({26:[12],32:[11],34:[26]}[i]):
  z=(b.t>=start)&(b.t<min(start+2,k));print(i,'rel',start,'kill',round(k,2),'r',np.round([b.r[z].min(),b.r[z].max()],1),'p',np.round([b.p[z].min(),b.p[z].max()],1),'accmax',round(max(b.acc[z]),1),'land',np.unique(b.land[z]),'thr',round(np.mean(b.thr[z]),1))
 print('topics', [x.name for x in u.data_list if 'esc' in x.name or 'rpm' in x.name])
