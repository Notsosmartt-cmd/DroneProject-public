import matplotlib.pyplot as plt,numpy as np
from scipy.integrate import cumulative_trapezoid
load=lambda n:np.genfromtxt(n+'.csv',delimiter=',',names=True).view(np.recarray)
b=load('../13');b=b[(b.t>=1.9)&(b.t<=3.46)]
fig,axes=plt.subplots(2,2,figsize=(12,7))
fig.suptitle('Flight 13    /    Gazebo ground truth and PX4 control tests',fontsize=18,x=.07,ha='left',y=.97)
for ax,title in zip(axes.flat,['Height above launch (m)','Nose-up pitch (degrees)','Automatic takeoff • distance from launch (m)','Automatic takeoff • nose-up pitch (degrees)']):
 ax.set_title(title,loc='left',fontsize=12);ax.grid(alpha=.18);ax.spines[['right','top']].set_visible(False);ax.set_xlabel('Seconds from arming')
for i,(key,real) in enumerate([('h',cumulative_trapezoid(b.up,b.t,initial=0)),('p',b.p)]):
 ax=axes[0,i]
 for f,l,c in [('rawMid','Stick replay','#175b93'),('biasMid','Added pitch','#bc530c')]:
  a=load(f);ax.plot(a.t,a[key],label=l,color=c)
 ax.plot(b.t,real,'--',label='Real estimate',color='#142d32',lw=2);ax.set_xlim(1.5,3.6);ax.legend(fontsize=8,loc='upper left')
for i,key in enumerate(['dist','p']):
 ax=axes[1,i]
 for f,l,c in [('autoMid','Default','#175b93'),('autoMidGain','3× horizontal I','#bc530c')]:
  for suf in ['','2']:
   a=load(f+suf);ax.plot(a.t,a[key],label=l if not suf else None,color=c,alpha=.45 if suf else 1)
 ax.legend(fontsize=8);ax.set_xlim(0,18)
fig.subplots_adjust(top=.85,left=.07,right=.97,hspace=.49,bottom=.14)
fig.text(.07,.035,'Exploratory 1.48× thrust coefficient. Real height integrates velocity before impact. Top panels show first runs. Lower panels show both repeats.',fontsize=9)
fig.savefig('comparison.png',dpi=155);fig.savefig('preview.jpg',dpi=68)
