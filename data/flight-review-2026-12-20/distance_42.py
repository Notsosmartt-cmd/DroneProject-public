# Flight 42: the program's distance against the video's in the same pictures, by where the program took it from; and the last 10 s before the landing.
import csv,json,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_fix/"; z=np.load(D+"video_measured.npz"); B,K=z["box"],z["kp"]; o=json.load(open(D+"offsets.json"))["video_offset"]; t=z["pts"]-z["pts"][0]+o; F=979.8; a=np.load(D+"attitude.npz"); P=np.degrees(np.interp(t,a["t"],a["pitch"]))
an=K[:,15:17]; an=np.max(np.where(an[:,:,2]>.5,an[:,:,1],-1),1); whole=(an>0)&(B[:,3]<1265)&(B[:,3]>an-15)&(B[:,3]-an<120)
f=np.tan(np.arctan((B[:,3]-640)/F)-np.radians(P+1)); hh=np.tan(np.arctan((B[:,1]-640)/F)-np.radians(P+1)); d=1.8/(f-hh); h=1.8*f/(f-hh)
R=list(csv.DictReader(open(D+"run_20261219_235048.csv"))); g=lambda k:np.array([float(r[k]) if r[k] not in("","nan") else np.nan for r in R]); rt=g("t_s"); src=np.array([r["range_source"] for r in R]); k=np.array([np.argmin(np.abs(rt-x)) for x in t])
for c in ("follow_range_m","range_m","ground_range_m","height_range_m"):
    v=g(c)[k]; q=whole&(t>20.2)&(t<39.2)&np.isfinite(v); r=v[q]/d[q]; print("%-16s against the video, %d pictures: middle %.2f (10%% %.2f, 90%% %.2f)"%(c,q.sum(),np.median(r),*np.percentile(r,[10,90])))
for s in sorted(set(src[k][whole&(t>20.2)&(t<39.2)])):
    q=whole&(t>20.2)&(t<39.2)&(src[k]==s); 
    if q.sum()>4: print("  when taken from %-10s: %3d pictures, the used distance / video %.2f"%(s,q.sum(),np.median(g("follow_range_m")[k][q]/d[q])))
print("the last seconds, Pi time: state, believed distance, from, believed height, barometer, forward order, people")
V=list(csv.DictReader(open(D+"run_20261219_235048_vision.csv"))); vt=np.array([float(v["t_s"]) for v in V])
for x in np.arange(29,40.1,.5): i=int(np.argmin(np.abs(rt-x))); r=R[i]; j=int(np.argmin(np.abs(vt-x))); print("  %.1f %-9s %5s %-10s %5s %5s %5s %s"%(x,r["state"],r["follow_range_m"][:4],r["range_source"],r["alt_seen_m"][:4],r["alt_m"][:4],r["forward_cmd_m_s"][:5],V[j]["n_det"]))
