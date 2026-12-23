# Both corrections tried on the recorded boxes of the follow (nothing on the drone): the chip's boxes moved down, and the lens angle.
# Against the PC's boxes on the clean video and, free of any angle, the barometer's 1.61 m descent (lens about 1.7 m up before the landing).
import csv,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; V=list(csv.DictReader(open(D+"run_20261219_211732_vision.csv"))); z=np.load(D+"video_measured.npz"); B=z["box"]; vt=z["pts"]-z["pts"][0]+46.84; a=np.load(D+"attitude.npz"); F=979.8
tv=[];bx=[]
for v in V:
    for tr in filter(None,v["tracks"].split("|")):
        f=tr.split(":")
        if f[0]==v["locked_id"] and f[5]=="1": tv.append(float(v["rx_s"])); bx.append([float(x) for x in f[1:5]])
tv=np.array(tv);bx=np.array(bx); P=np.degrees(np.interp(tv,a["t"],a["pitch"])); j=np.array([np.argmin(np.abs(vt-x)) for x in tv]); ok=(np.abs(vt[j]-tv)<.04)&np.isfinite(B[j,0])&(B[j,3]<1265)&(B[j,1]>15)&(tv>64)&(tv<156.9); top,sole=B[j,1],B[j,3]
def geo(t,s,m,H=1.8): f=np.tan(np.arctan((s-640)/F)-np.radians(P+m)); h=np.tan(np.arctan((t-640)/F)-np.radians(P+m)); return H/(f-h),H*f/(f-h)
h=bx[:,3]; step=np.interp(h,[270,310],[38,69]); odd=np.arange(len(tv))//60%2==0      # sizes learned on half the flight below, judged on the other
lo=ok&odd&(h<270); hi=ok&odd&(h>310); s1,s2=np.median(((top+sole)/2-bx[:,1])[lo]),np.median(((top+sole)/2-bx[:,1])[hi]); step=np.interp(h,[270,310],[s1,s2]); print("shift learned on every other 4 s: %.0f px small, %.0f px large"%(s1,s2))
T=geo(top,sole,.5); q=ok&~odd
print("judged on the other half, %d pictures. Off from the video (angle +0.5): distance middle, 90%% within | height middle, 90%% within"%q.sum())
for n,sh,m in(("as flown",0,-11.62),("boxes only",1,-11.62),("angle only",0,.5),("both",1,.5)):
    d,hh=geo(bx[:,1]-h/2+sh*step,bx[:,1]+h/2+sh*step,m); e,g=(d-T[0])[q],(hh-T[1])[q]; l=ok&(tv>153.5); lh=np.median(hh[l]); print("  %-11s %+.2f, %.2f | %+.2f, %.2f | before the landing %.2f m up (barometer 1.7)"%(n,np.median(e),np.percentile(np.abs(e),90),np.median(g),np.percentile(np.abs(g),90),lh))
