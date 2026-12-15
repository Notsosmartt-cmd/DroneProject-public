from show import *
from pyulog import ULog
s=np.load('s.npy')
db=10*np.log10((s[:,65:260]**2).mean(1))
for i in range(12,18):
 b=load(i);u=ULog(f'log_{i}.ulg')
 k=b.t[b.kill>0][0]; start=u.start_timestamp/1e6
 print(i,round(start,3),k,[m.message for m in u.logged_messages[5:] if 'disarm' not in m.message][:6])
 j=round((start+k+25)*10)
 print(j/10,' '.join(str(int(v)) for v in db[j-10:j+16]))
 mask=(b.kill==0)&(b.thr>25)
 if not mask.any():continue
 for n in 'thr p ps gyro ys torque'.split():print(n,np.round([min(b[n][mask]),np.median(b[n][mask]),max(b[n][mask])],1),end=' ')
 print()
 print('param',*[u.initial_parameters.get(x) for x in ['MPC_MAN_TILT_MAX','MPC_THR_HOVER','SENS_BOARD_ROT','SENS_BOARD_Y_OFF','SENS_BOARD_YAW_OFF','BAT1_N_CELLS','CA_ROTOR0_AZ']])
