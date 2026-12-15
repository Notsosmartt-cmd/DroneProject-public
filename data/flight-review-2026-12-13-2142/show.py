import numpy as np
def load(i):return np.genfromtxt(str(i)+'.csv',delimiter=',',names=True).view(np.recarray)
a=load(13)
if __name__=='__main__':
 print('t thr roll pitch yaw rs r ps p ys gyro h up acc V m1 m2 m3 m4 torque')
 for j in a[50:245:5]:
  print(' '.join('%g'%round(j[k],2 if k[0]=='m' or k in ['h','up'] else 1) for k in 't thr roll pitch yaw rs r ps p ys gyro h up acc V m1 m2 m3 m4 torque'.split()))
