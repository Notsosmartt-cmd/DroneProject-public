# Flight 42 (the first with the angle and box fix): height over the wearer's feet and distance by the clean video (lens +1.0 against the Pixhawk's level), against what the program believed. Pi's clock.
import csv,json,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_fix/"; z=np.load(D+"video_measured.npz"); B,K=z["box"],z["kp"]; t=z["pts"]-z["pts"][0]; F=979.8; a=np.load(D+"attitude.npz"); V=list(csv.DictReader(open(D+"run_20261219_235048_vision.csv"))); tv=[];bx=[]
for v in V:
    for tr in filter(None,v["tracks"].split("|")):
        f=tr.split(":")
        if f[0]==v["locked_id"] and f[5]=="1": tv.append(float(v["rx_s"])); bx.append([float(x) for x in f[1:5]])
tv=np.array(tv);bx=np.array(bx); cx=(B[:,0]+B[:,2])/2; best=min((np.nanmedian(np.abs(np.interp(t+o,tv,bx[:,0])-cx)[(t+o>8)&(t+o<39)]),o) for o in np.arange(0,12,.01)); t=t+best[1]; print("video = Pi time - %.2f (within %.1f px)"%(best[1],best[0]))
j=np.array([np.argmin(np.abs(tv-x)) for x in t]); same=(np.abs(tv[j]-t)<.05)&(np.abs(bx[j,0]-cx)<40); P=np.degrees(np.interp(t,a["t"],a["pitch"])); an=K[:,15:17]; an=np.max(np.where(an[:,:,2]>.5,an[:,:,1],-1),1); whole=same&(an>0)&(B[:,3]<1265)&(B[:,3]>an-15)&(B[:,3]-an<120)
def geo(top,sole,m,H=1.8): f=np.tan(np.arctan((sole-640)/F)-np.radians(P+m)); h=np.tan(np.arctan((top-640)/F)-np.radians(P+m)); return H/(f-h),H*f/(f-h)
d,h=geo(B[:,1],B[:,3],1.); R=list(csv.DictReader(open(D+"run_20261219_235048.csv"))); g=lambda k:np.array([float(r[k]) if r[k] not in("","nan") else np.nan for r in R]); rt,seen,use,al,bias=g("t_s"),g("alt_seen_m"),g("follow_range_m"),g("alt_m"),g("alt_bias_est_m")
print("boxes, after the program's shift, against the PC's: middle %+.0f px (the drone's video draws them as the chip gave them, shifted in the program only)"%np.median(((B[:,1]+B[:,3])/2-bx[j,1])[whole]))
print("3 s steps: by the video distance / height | believed distance / height | barometer, correction")
for s in range(8,46,3):
    q=whole&(t>=s)&(t<s+3); r=(rt>=s)&(rt<s+3); print("%3d %3d | %s | %.1f %.1f | %.1f %.1f"%(s,q.sum(),"%.1f  %.1f"%(np.median(d[q]),np.median(h[q])) if q.sum()>3 else "not whole in the picture",np.nanmedian(use[r]),np.nanmedian(seen[r]),np.nanmedian(al[r]),np.nanmedian(bias[r])))
q=whole&(t>28.2)&(t<39.2); print("follow from 8 s in (28-39 s): height middle %.2f (10%% %.2f, 90%% %.2f), lens under 1.8 m %.0f%%; distance middle %.2f (10%% %.2f, 90%% %.2f), in 1.8-3.2 m %.0f%%; %d pictures"%(np.median(h[q]),*np.percentile(h[q],[10,90]),100*np.mean(h[q]<1.8),np.median(d[q]),*np.percentile(d[q],[10,90]),100*np.mean((d[q]>1.8)&(d[q]<3.2)),q.sum()))
r=(rt>28.2)&(rt<39.2); print("believed then: height %.2f, distance %.2f; wearer cut by the bottom edge %.0f%% of the follow's pictures"%(np.nanmedian(seen[r]),np.nanmedian(use[r]),100*np.mean(B[same&(t>20.2)&(t<39.2),3]>=1265)))
l1=(rt>36)&(rt<39.6); l0=(rt>48)&(rt<52); print("landing: barometer before %.2f, on the ground %.2f -> came down %.2f m; by the video before it %.2f (pictures %d)"%(np.nanmedian(al[l1]),np.nanmedian(al[l0]),np.nanmedian(al[l1])-np.nanmedian(al[l0]),np.median(h[whole&(t>36)&(t<39.6)]) if (whole&(t>36)&(t<39.6)).sum()>2 else np.nan,(whole&(t>36)&(t<39.6)).sum()))
json.dump({"video_offset":best[1]},open(D+"offsets.json","w"))
