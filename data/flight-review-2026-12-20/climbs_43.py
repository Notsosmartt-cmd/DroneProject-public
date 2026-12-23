# Flight 43: at each climb and each loss, how near the wearer truly was (the clean video, lens +1.0) and whether the feet were in the picture.
import csv,json,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-21_fix2/"; z=np.load(D+"video_measured.npz"); B,K=z["box"],z["kp"]; t=z["pts"]-z["pts"][0]; F=979.8
def rows(p): return [r for r in csv.DictReader(l for l in open(p,encoding="utf-8",errors="replace") if "\0" not in l)]
V=rows(D+"run_20261220_012735_vision.csv"); R=rows(D+"run_20261220_012735.csv"); tv=[];bx=[]
for v in V:
    for tr in filter(None,v["tracks"].split("|")):
        f=tr.split(":")
        if f[0]==v["locked_id"] and f[5]=="1": tv.append(float(v["rx_s"])); bx.append([float(x) for x in f[1:5]])
tv=np.array(tv);bx=np.array(bx); cx=(B[:,0]+B[:,2])/2; best=min((np.nanmedian(np.abs(np.interp(t+o,tv,bx[:,0])-cx)[(t+o>100)&(t+o<190)]),o) for o in np.arange(85,105,.01)); t=t+best[1]; print("video = Pi time - %.2f (within %.1f px)"%(best[1],best[0])); json.dump({"video_offset":best[1]},open(D+"offsets.json","w"))
mav="scratch/mavenv/Scripts/python.exe"
def g(k):
    o=[]
    for r in R:
        try:o.append(float(r[k]))
        except: o.append(np.nan)
    return np.array(o)
rt,fr,src=g("t_s"),g("follow_range_m"),np.array([r["range_source"] for r in R])
# true distance from the body's height in the picture alone (works with the feet cut off; wearer 1.80 m, lens +1.0, the drone's pitch from the run log)
pt=np.interp(t,rt,g("pitch_deg")); top,bot=B[:,1],B[:,3]
def ang(v): return np.degrees(np.arctan((v-640)/F))-(pt+1.0)
cut=bot>=1265; whole=np.isfinite(top)&~cut
fe=np.tan(np.radians(ang(bot))); he=np.tan(np.radians(ang(top))); dist=1.8/(fe-he); high=1.8*fe/(fe-he)
for name,events in (("climb",[127.37,135.02,172.47,179.37]),("loss",[121.12,125.77,127.92,131.07,134.37,135.67,171.17,176.72,178.07,179.97])):
    for x in events:
        q=(t>x-1.0)&(t<=x+0.2); w=q&whole; c=q&cut; k=(rt>x-1.0)&(rt<=x)
        print("%-5s %.2f: feet in the picture %d of %d pictures; true distance (whole body) %s; program's distance %s from %s; nobody in the picture %d"%(name,x,w.sum(),q.sum(),np.round(np.median(dist[w]),1) if w.sum() else "-",np.round(np.nanmedian(fr[k]),1),sorted(set(src[k])),(q&~np.isfinite(top)).sum()))
f=(t>114.97)&(t<195.97); print("follow: feet cut off in %.0f%% of the pictures with the wearer, nobody found in %.0f%%; true height over the feet (whole body) middle %.2f"%(100*np.mean(cut[f&np.isfinite(top)]),100*np.mean(~np.isfinite(top[f])),np.median(high[f&whole])))
