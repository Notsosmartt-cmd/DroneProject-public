from pyulog import ULog
import glob,math
p={l.split()[2]:float(l.split()[3]) for l in open(glob.glob('../flight-review-2026-12-12-1333/pixhawk-after-tilt10-post-reboot*.params')[0]) if not l.startswith('#') and len(l.split())==5}
for i in range(12,18):
 u=ULog(f'log_{i}.ulg');q=u.initial_parameters
 print(i,len(p.keys()&q.keys()),[(k,p[k],q[k]) for k in sorted(p.keys()&q.keys()) if not math.isclose(p[k],q[k],abs_tol=1e-6,rel_tol=1e-7)][:10])
