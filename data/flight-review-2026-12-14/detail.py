from info import *
for i in [18,23,25,26,27,28,29,30,31,32,33,34]:
 n,b,u=load(i);off=u.start_timestamp/1e6+dict(Fourth=-99.75,Fifth=-27.9,Sixth=-53.65)[n]
 k=b.t[b.kill>0][0]
 print(i, 'video thr vzsp tz pitchPS pitch roll yawSP actual h up acc V % warn kill')
 for j in b[(b.t>2.5)&(b.t<k+1.5)][::(50 if i==34 else 80)]:
  print('%.1f'% (j.t+off),*['%g'%round(j[x],1 if x in ['vzsp','tz','h','up','V'] else 0) for x in 'thr vzsp tz ps p r ys gyro h up acc V'.split()],round(j.rem*100),int(j.warn),int(j.kill))
 print('shock',[(round(j.t+off,2),round(j.acc)) for j in sorted(b,key=lambda j:-j.acc)[:2]], 'warn',[(round(j.t+off,2),j.warn) for j in b[1:][np.diff(b.warn)!=0]])
