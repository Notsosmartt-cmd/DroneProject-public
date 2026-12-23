# Height over the wearer's feet and distance from the clean video, with the lens angle measured on the house (+0.7) beside the one the program assumes (-11.62).
# The test that uses no camera angle and no picture at all: how far the barometer came down in the landing.
import csv,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; z=np.load(D+"video_measured.npz"); B,K=z["box"],z["kp"]; t=z["pts"]-z["pts"][0]+46.84; a=np.load(D+"attitude.npz"); P=np.degrees(np.interp(t,a["t"],a["pitch"])); F=979.8
an=K[:,15:17]; an=np.max(np.where(an[:,:,2]>.5,an[:,:,1],-1),1); full=np.isfinite(B[:,0])&(an>0)&(B[:,3]<1265)&(B[:,3]>an-15)&(B[:,3]-an<120)
def geo(top,sole,m,H=1.8):
    f=np.tan(np.arctan((sole-640)/F)-np.radians(P+m)); h=np.tan(np.arctan((top-640)/F)-np.radians(P+m)); return H/(f-h),H*f/(f-h)
R=list(csv.DictReader(open(D+"run_20261219_211732.csv")))
def c(k):
    o=[]
    for r in R:
        try:o.append(float(r[k]))
        except:o.append(np.nan)
    return np.array(o)
rt,alt,seen,use,bias=c("t_s"),c("alt_m"),c("alt_seen_m"),c("follow_range_m"),c("alt_bias_est_m")
A={m:geo(B[:,1],B[:,3],m) for m in(-11.62,.2,.7,1.3)}; d,h=A[.7]; d0,h0=A[-11.62]
print("5 s steps: with the measured angle distance / height over the feet | with the assumed angle | the program believed distance / height | barometer")
for s in range(48,157,5):
    q=full&(t>=s)&(t<s+5); r=(rt>=s)&(rt<s+5)
    if q.sum()>4: print("%3d | %.1f  %.1f | %.1f  %.1f | %.1f  %.1f | %5.1f"%(s,np.median(d[q]),np.median(h[q]),np.median(d0[q]),np.median(h0[q]),np.nanmedian(use[r]),np.nanmedian(seen[r]),np.nanmedian(alt[r])))
for lo,hi in((48,62.8),(73,104),(109,156.8),(73,156.8)):
    q=full&(t>=lo)&(t<hi); print("%g-%g s: height middle %.1f (10%% %.1f, 90%% %.1f); distance middle %.1f, in 1.8-3.2 m %.0f%%; under 1.8 m high (below the top of the head) %.0f%%; with +0.2 / +1.3 deg: height %.1f / %.1f"%(lo,hi,np.median(h[q]),*np.percentile(h[q],[10,90]),np.median(d[q]),100*np.mean((d[q]>1.8)&(d[q]<3.2)),100*np.mean(h[q]<1.8),np.median(A[.2][1][q]),np.median(A[1.3][1][q])))
e=full&(t>153.5)&(t<156.9); g=(rt>154)&(rt<156.8); l=(rt>159.5)&(rt<162); print("landing: barometer before %.2f, on the ground %.2f: came down %.2f m, so the lens was about %.1f m up; by the video then: measured angle %.1f, assumed angle %.1f"%(np.nanmedian(alt[g]),np.nanmedian(alt[l]),np.nanmedian(alt[g])-np.nanmedian(alt[l]),np.nanmedian(alt[g])-np.nanmedian(alt[l])+.12,np.median(h[e]),np.median(h0[e])),"| pictures",e.sum())
# the climb: barometer on the ground and at the hover, the owner standing 5 to 6 m off
g0=(rt>43)&(rt<45); g1=(rt>55)&(rt<62); e=full&(t>55)&(t<62); print("hover after take-off: barometer up %.2f m; video: measured angle %.1f, assumed angle %.1f (over the owner's feet)"%(np.nanmedian(alt[g1])-np.nanmedian(alt[g0]),np.median(h[e]),np.median(h0[e])))
