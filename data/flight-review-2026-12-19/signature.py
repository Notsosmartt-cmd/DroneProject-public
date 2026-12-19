"""What the drone does in the first seconds after the motors' start: real take-offs beside simulated ones. python signature.py LOG.ulg ..."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from compare import ld
print("%-24s | lean at 1.6 / 2.0 / 2.5 / 3.5 s: roll (minus left), nose (from the start) | turned by 6 s, deg | climbed by 6 s, m | front left, rear right order at 2.5 s"%"flight")
for f in sys.argv[1:]:
    try: g,tm,c,ta,R,P,Y,tw,W,tp,z=ld(f)
    except Exception as e: print(f,e); continue
    s=tm[np.argmax(c.mean(0)>.03)]; I=np.interp; r0,p0,y0,z0=I(s,ta,R),I(s,ta,P),I(s,ta,Y),I(s,tp,z); n=f.replace("\\","/").split("/")[-2]
    print("%-24s | %s | %+5.0f | %+.2f | %.2f %.2f"%(n,"  ".join("%+.0f %+.0f"%(I(s+t,ta,R)-r0,I(s+t,ta,P)-p0) for t in(1.6,2.0,2.5,3.5)),I(s+6,ta,Y)-y0,z0-I(s+6,tp,z),I(s+2.5,tm,c[2]),I(s+2.5,tm,c[3])))
