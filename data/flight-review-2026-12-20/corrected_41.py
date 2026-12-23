# The corrections worked out on the first follow (flight 40: boxes 41/71 px down, lens about +1 against the Pixhawk's level) tried on flight 41, which had no part in them.
# Two judges: the PC's boxes on the clean video, and, free of any lens angle, how far the barometer came down in the landing from the hover.
import csv,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_pole/"; F=979.8; z=np.load(D+"video_measured.npz"); B=z["box"]; vt=z["pts"]-z["pts"][0]+80.15; a=np.load(D+"attitude.npz"); V=list(csv.DictReader(open(D+"run_20261219_213742_vision.csv"))); tv=[];bx=[]
for v in V:
    for tr in filter(None,v["tracks"].split("|")):
        f=tr.split(":")
        if f[0]==v["locked_id"] and f[5]=="1": tv.append(float(v["rx_s"])); bx.append([float(x) for x in f[1:5]])
tv=np.array(tv);bx=np.array(bx); P=np.degrees(np.interp(tv,a["t"],a["pitch"])); j=np.array([np.argmin(np.abs(vt-x)) for x in tv]); cx=(B[j,0]+B[j,2])/2; whole=(np.abs(vt[j]-tv)<.05)&(np.abs(cx-bx[:,0])<40)&(B[j,3]<1265)&(B[j,1]>15)
def geo(t,s,m,H=1.8): f=np.tan(np.arctan((s-640)/F)-np.radians(P+m)); h=np.tan(np.arctan((t-640)/F)-np.radians(P+m)); return H/(f-h),H*f/(f-h)
h=bx[:,3]; sh=np.interp(h,[270,310],[41,71]); T=geo(B[j,1],B[j,3],1.); q=whole&(tv>96)&(tv<122)
R=list(csv.DictReader(open(D+"run_20261219_213742.csv"))); g=lambda k:np.array([float(r[k]) if r[k] not in("","nan") else np.nan for r in R]); rt,al=g("t_s"),g("alt_m"); hov=np.nanmedian(al[(rt>140)&(rt<172)]); gnd=np.nanmedian(al[(rt>183.5)&(rt<185.2)]); up=hov-gnd+.12; e=whole&(tv>140)&(tv<172)
print("follow: %d pictures; hover before the landing: %d pictures, the barometer came down %.2f m, so the lens was about %.1f m up over where it landed"%(q.sum(),e.sum(),hov-gnd,up))
for n,k,m in(("as flown",0,-11.62),("boxes only",1,-11.62),("angle only",0,1.),("both",1,1.)):
    d,hh=geo(bx[:,1]-h/2+k*sh,bx[:,1]+h/2+k*sh,m); x,y=(d-T[0])[q],(hh-T[1])[q]; print("  %-11s distance off %+.2f (90%% within %.2f), height off %+.2f (90%% within %.2f) | hover %.1f m up"%(n,np.median(x),np.percentile(np.abs(x),90),np.median(y),np.percentile(np.abs(y),90),np.median(hh[e])))
