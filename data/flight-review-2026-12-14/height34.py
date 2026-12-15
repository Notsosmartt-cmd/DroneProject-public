from info import *
import matplotlib.pyplot as plt
n,b,u=load(34)
t=b.t+99.47
def get(topic,k):
 d=u.get_dataset(topic).data
 return d[k][(np.searchsorted(d['timestamp']/1e6-53.65,t,'right')-1).clip(0)]
der=-get('vehicle_local_position','z_deriv')
bar=get('vehicle_air_data','baro_alt_meter')
sp=-b.vzsp
w=np.where(np.isfinite(get('trajectory_setpoint','position[2]')),0,np.minimum(abs(sp)/.7,1))
bl=der*w+(1-w)*b.up
ht=get('hover_thrust_estimate','hover_thrust')
hv=get('hover_thrust_estimate','valid')
for x,y in [(111,121),(111,124),(120,132)]:
 z=(t>=x)&(t<y)
 print(x,y,'sp, vz, derivative, w, blended, hover, valid, baro step, h step',np.round([*[np.mean(r[z]) for r in (sp,b.up,der,w,bl,ht,hv)],np.diff(bar[z][[0,-1]])[0],np.diff(b.h[z][[0,-1]])[0]],3))
fig,axes=plt.subplots(3,1,figsize=(10,6.4),sharex=True,layout='constrained')
for ax,unit,lines in zip(axes,['Stick (%)','Speed (m/s)','Change (m)'],[[(b.thr,'Throttle stick'),(t*0+50,'Center')],[(sp,'Requested, up positive'),(b.up,'Estimated vertical speed'),(der,'Height derivative')],[(b.h,'Local height'),(bar,'Barometer'),(np.cumsum(b.up)*.02,'Integrated vertical speed')]]):
 for y,label in lines:
  if unit.startswith('Change'):y=y-np.mean(y[(t>110)&(t<111)])
  ax.plot(t,y,label=label,lw=1.6)
 ax.set_ylabel(unit);ax.set_xlim(108,132);ax.grid(alpha=.2);ax.axvspan(111,123,color='#38a989',alpha=.12);ax.legend(loc='upper left',ncol=3,fontsize=8)
axes[0].set_title('Sixth · log 34     |     Green interval shows the visible rise before frame exit')
axes[-1].set_xlabel('Video seconds · height relative to 110–111 s')
fig.savefig('Sixth/height34.png',dpi=135)
