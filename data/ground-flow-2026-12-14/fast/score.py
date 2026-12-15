import numpy as np
x=np.genfromtxt('actual_pipeline.csv',delimiter=',',names=True)
for k in ('base','delay','drop'):
 accepted=x[k+'_ok']==1; sent=x[k+'_ok']>=0; dur=x[k+'_span'];tt=x['time']; n=x['north'];e=x['east'];ok=accepted&(tt-dur>=tt[0]);vn=(n-np.interp(tt-dur,tt,n))/np.maximum(dur,1e-6);ve=(e-np.interp(tt-dur,tt,e))/np.maximum(dur,1e-6);err=np.hypot(x[k+'_n']-vn,x[k+'_e']-ve);print(k,'input',sum(sent),'accepted',sum(accepted),'fraction',round(accepted.sum()/sent.sum(),3),'error median/p90',np.round(np.percentile(err[ok],[50,90]),3),'max',round(max(err[ok]),3),'max gap',round(max(np.diff(tt[accepted])),3))
 for low,hi in [(109,110),(110,111),(111,112)]:
  z=(tt>=low)&(tt<hi);print(low,'inputs',sum(sent&z),'outputs',sum(accepted&z),'median_error',round(float(np.median(err[z&ok])),3) if any(z&ok) else '-')

