# Flight 41: height over the wearer's feet and distance from the clean video with the measured lens angle (+1.0 against the Pixhawk's level), beside what the program believed. Pi's clock.
import csv,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_pole/"; z=np.load(D+"video_measured.npz"); B,K=z["box"],z["kp"]; t=z["pts"]-z["pts"][0]; F=979.8; a=np.load(D+"attitude.npz"); V=list(csv.DictReader(open(D+"run_20261219_213742_vision.csv"))); tv=[];bx=[]
for v in V:
    for tr in filter(None,v["tracks"].split("|")):
        f=tr.split(":")
        if f[0]==v["locked_id"] and f[5]=="1": tv.append(float(v["rx_s"])); bx.append([float(x) for x in f[1:5]])
tv=np.array(tv);bx=np.array(bx); cx=(B[:,0]+B[:,2])/2; best=min((np.nanmedian(np.abs(np.interp(t+o,tv,bx[:,0])-cx)[(t+o>80)&(t+o<122)]),o) for o in np.arange(76,84,.01)); t=t+best[1]; print("video = Pi time - %.2f (within %.1f px)"%(best[1],best[0]))
j=np.array([np.argmin(np.abs(tv-x)) for x in t]); same=(np.abs(tv[j]-t)<.05)&(np.abs(bx[j,0]-cx)<40); P=np.degrees(np.interp(t,a["t"],a["pitch"])); an=K[:,15:17]; an=np.max(np.where(an[:,:,2]>.5,an[:,:,1],-1),1); full=same&(an>0)&(B[:,3]<1265)&(B[:,3]>an-15)&(B[:,3]-an<120)
def geo(top,sole,m,H=1.8): f=np.tan(np.arctan((sole-640)/F)-np.radians(P+m)); h=np.tan(np.arctan((top-640)/F)-np.radians(P+m)); return H/(f-h),H*f/(f-h)
d,h=geo(B[:,1],B[:,3],1.); R=list(csv.DictReader(open(D+"run_20261219_213742.csv"))); g=lambda k:np.array([float(r[k]) if r[k] not in("","nan") else np.nan for r in R]); rt,seen,use=g("t_s"),g("alt_seen_m"),g("follow_range_m")
sh=((B[:,1]+B[:,3])/2-bx[j,1])[full]; bh=(B[:,3]-B[:,1])[full]; print("boxes too high by %.0f px (under 270 px tall), %.0f px (over 310)"%(np.median(sh[bh<270]) if (bh<270).any() else np.nan,np.median(sh[bh>310])))
print("3 s steps: by the video distance / height | believed distance / height")
for s in range(80,124,3):
    q=full&(t>=s)&(t<s+3); r=(rt>=s)&(rt<s+3); print("%3d %3d | %s | %.1f %.1f"%(s,q.sum(),"%.1f  %.1f"%(np.median(d[q]),np.median(h[q])) if q.sum()>3 else "not whole in the picture",np.nanmedian(use[r]),np.nanmedian(seen[r])))
q=full&(t>98)&(t<121.9); print("98-122 s: height middle %.1f (10%% %.1f, 90%% %.1f), lens under 1.8 m %.0f%%; distance middle %.1f, in 1.8-3.2 m %.0f%%, nearest with the whole body %.1f"%(np.median(h[q]),*np.percentile(h[q],[10,90]),100*np.mean(h[q]<1.8),np.median(d[q]),100*np.mean((d[q]>1.8)&(d[q]<3.2)),d[q].min()))
# nearest by the head alone: the shoulders' width is not used; box width of the head is not known, so the body's box width against its width when whole
w=B[:,2]-B[:,0]; n=same&(t>117.5)&(t<120); print("wearer cut by the bottom edge in",int((same&(B[:,3]>=1265)&(t>95)&(t<122.5)).sum()),"of",int((same&(t>95)&(t<122.5)).sum()),"pictures of the follow")
