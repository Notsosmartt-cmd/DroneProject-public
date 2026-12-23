# The drone's own boxes, height and distance against the video measured again on the PC. Pi time throughout (log time + 42.63 s).
import csv,numpy as np
from pyulog import ULog
D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; z=np.load(D+"video_measured.npz"); B,K,p=z["box"],z["kp"],z["pts"]-z["pts"][0]
V=list(csv.DictReader(open(D+"run_20261219_211732_vision.csv"))); R=list(csv.DictReader(open(D+"run_20261219_211732.csv")))
tv=[];bx=[]
for v in V:
    for tr in filter(None,v["tracks"].split("|")):
        f=tr.split(":")
        if f[0]==v["locked_id"] and f[5]=="1": tv.append(float(v["rx_s"])); bx.append([float(x) for x in f[1:5]])
tv=np.array(tv); bx=np.array(bx); cx=(B[:,0]+B[:,2])/2; cy=(B[:,1]+B[:,3])/2; best=None
for off in np.arange(44,50,.01):
    x=p+off; q=np.isfinite(cx)&(x>64)&(x<156); e=np.median(np.abs(np.interp(x[q],tv,bx[:,0])-cx[q])); best=min(best or (9e9,0),(e,off))
off=best[1]; t=p+off; print("video starts at Pi time %.2f (picture positions agree within %.0f px, middle of all)"%(off,best[0]))
I=lambda a,b:np.interp(t,a,b); dr=np.c_[[I(tv,bx[:,i]) for i in range(4)]].T; near=np.min(np.abs(tv[None,:]-t[:,None]),1)<.08
u=ULog(D+"log_40.ulg"); d={(x.name,x.multi_id):x.data for x in u.data_list}; s0=float(u.start_timestamp); a=d[("vehicle_attitude",0)]; w,x,y,zz=[a["q[%d]"%i] for i in range(4)]; pit=np.degrees(np.arcsin(np.clip(2*(w*y-zz*x),-1,1))); ta=(a["timestamp"]-s0)/1e6+42.63
rc=np.array([[float(r[k]) if r[k] not in("","nan") else np.nan for k in("t_s","pitch_deg","alt_m","alt_seen_m","cam_height_pic_m","follow_range_m","height_range_m","ground_range_m")] for r in R])
# time of the picture itself: the lag that makes the log's nose angle fit the horizon best is found with the head/feet rows below
MP=-11.62; fy=979.8; H=1.8; ank=K[:,15:17]; ankle=np.max(np.where(ank[:,:,2]>.5,ank[:,:,1],-1),1); ankle[ankle<0]=np.nan; top=B[:,1]; sole=B[:,3]
full=near&np.isfinite(top)&np.isfinite(ankle)&(sole<1265)&(sole-ankle<120)&(sole>ankle-15)
print("pictures with the whole body, ankles found:",full.sum())
db=dr[:,1]+dr[:,3]/2; dt=dr[:,1]-dr[:,3]/2
for lo,hi in((64,104),(104,157),(64,157)):
    q=full&(t>=lo)&(t<hi); print(" %d-%d s: the drone's box ends %.0f px above the soles (middle; 10%% of pictures over %.0f), starts %.0f px from the head's top; its height is %.0f%% of the true box"%(lo,hi,np.median(sole[q]-db[q]),np.percentile(sole[q]-db[q],90),np.median(dt[q]-top[q]),100*np.median(dr[q,3]/(sole-top)[q])))
def geo(head,feet,pitch,mp=MP):
    T=pitch+mp; F=np.degrees(np.arctan((feet-640)/fy))-T; E=np.degrees(np.arctan((head-640)/fy))-T; s=np.tan(np.radians(F))-np.tan(np.radians(E)); return H/s, H*np.tan(np.radians(F))/s
# the picture's lag behind the log's attitude
L=[]
for lag in np.arange(-.15,.3,.01):
    P=np.interp(t-lag,ta,pit); dd,hh=geo(top,sole,P); q=full&(t>66)&(t<156); L.append((np.median(np.abs(np.diff(hh[q]))),lag))
lag=min(L)[1]; P=np.interp(t-lag,ta,pit); dd,hh=geo(top,sole,P); print("picture is %.2f s behind the arrival time used"%lag)
alt=np.interp(t,rc[:,0],rc[:,2]); seen=np.interp(t,rc[:,0],rc[:,3]); pic=np.interp(t,rc[:,0],rc[:,4]); fr=np.interp(t,rc[:,0],np.where(np.isfinite(rc[:,5]),rc[:,5],3)); hr=np.interp(t,rc[:,0],np.where(np.isfinite(rc[:,6]),rc[:,6],3))
# is the camera angle right? a wrong angle makes the height grow or shrink with the distance: h = h0 + slope * distance, barometer taken out in 3 s pieces
def slope(mp):
    dd,hh=geo(top,sole,P,mp); S=[];W=[]
    for c in np.arange(66,154,3):
        q=full&(t>=c)&(t<c+3)
        if q.sum()<12 or np.ptp(dd[q])<.8: continue
        y=hh[q]-alt[q]; A=np.c_[np.ones(q.sum()),dd[q]]; S.append(np.linalg.lstsq(A,y,rcond=None)[0][1]); W.append(np.var(dd[q])*q.sum())
    S=np.array(S);W=np.array(W); return np.average(S,weights=W),len(S),np.median(S)
for mp in(-15,-13,-11.62,-10,-8,-6,-4): print("  camera angle %.1f: height rises %.3f m per metre of distance (pieces %d, middle %.3f)"%((mp,)+slope(mp)))
print("5 s steps | by the video: distance, height over the feet | the drone: distance used, body, height believed, its picture height | barometer")
for c in range(48,157,5):
    q=full&(t>=c)&(t<c+5); n=near&(t>=c)&(t<c+5)
    if q.sum()<5: print(c,"whole body in",q.sum(),"pictures only"); continue
    print("%3d %3d | %.1f  %.1f | %.1f  %.1f  %.1f  %.1f | %.1f"%(c,q.sum(),np.median(dd[q]),np.median(hh[q]),np.median(fr[n]),np.median(hr[n]),np.median(seen[n]),np.median(pic[n]),np.median(alt[n])))
for lo,hi in((73,83),(83,104),(109,157),(73,157)):
    q=full&(t>=lo)&(t<hi); print("%d-%d s by the video: distance middle %.1f, in 1.8-3.2 m %.0f%%; height middle %.1f (10%% %.1f, 90%% %.1f)"%(lo,hi,np.median(dd[q]),100*np.mean((dd[q]>1.8)&(dd[q]<3.2)),np.median(hh[q]),*np.percentile(hh[q],[10,90])))
np.savez(D+"video_check.npz",t=t,d=dd,h=hh,full=full,P=P)
