import numpy as np
import matplotlib.pyplot as plt
fig,axes=plt.subplots(4,1,figsize=(11,9),sharex=True,layout='constrained')
for case,label in [('replay34_baseline','Nominal'),('replay34_thrust_low','Thrust coefficient -20%'),('replay34_voltage_surrogate','Motor speed cap ? 10.5/11.5')]:
 d=np.genfromtxt(case+'/compare.csv',delimiter=',',names=True);t=d['t']
 for ax,k in zip(axes,['sim_groundtruth_h','sim_up','sim_motor','sim_stick']):ax.plot(t,d[k],label=label)
for ax,k in zip(axes,['real_estimated_h','real_estimated_up','real_motor','real_stick']):ax.plot(t,d[k],c='black',linewidth=2,label='Flight log 34')
for ax,label in zip(axes,['height relative to start (m)','vertical velocity up (m/s)','mean motor request','normalized throttle']):ax.set_ylabel(label);ax.grid(alpha=.25);ax.legend(fontsize=8,ncol=2)
axes[-1].set_xlabel('seconds from first log sample / simulation replay start')
fig.savefig('replay34_comparison.png',dpi=130)
