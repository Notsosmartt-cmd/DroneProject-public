import csv,collections,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; R=list(csv.DictReader(open(D+"run_20261219_211732.csv"))); V=list(csv.DictReader(open(D+"run_20261219_211732_vision.csv")))
def c(rows,k):
    o=[]
    for r in rows:
        try:o.append(float(r[k]))
        except:o.append(np.nan)
    return np.array(o)
t=c(R,"t_s"); sh=c(R,"range_m"); gr=c(R,"ground_range_m"); hr=c(R,"height_range_m"); seen=c(R,"alt_seen_m"); cam=c(R,"cam_height_pic_m"); alt=c(R,"alt_m"); src=np.array([r["range_source"] for r in R]); b=c(R,"alt_bias_est_m")
print("5 s steps: height it believed | height the picture gave (middle) | barometer | correction; distance: shoulders, body, ground")
for a in range(65,157,5):
    q=(t>=a)&(t<a+5); s=q&(src=="shoulders"); print(a,*["%.1f"%np.nanmedian(x) for x in(seen[q],cam[q],alt[q],b[q])],"|",*["%.1f"%np.nanmedian(x) if len(x) else "-" for x in(sh[s],hr[q],gr[q])],"| forward order %.1f..%.1f"%(np.nanmin(c(R,"forward_cmd_m_s")[q]),np.nanmax(c(R,"forward_cmd_m_s")[q])))
G=(t>=73)&(t<156.85); x=sh[G]; print("jumps of the used distance over 1 m within 0.15 s:",int(np.sum(np.abs(x[3:]-x[:-3])>1)),"of",G.sum(),"rows; source changes",int(np.sum(src[G][1:]!=src[G][:-1])))
k=collections.Counter(); sc=c(R,"identity_score"); m=[r["identity_mode"] for r in R]; print("identity modes",collections.Counter(np.array(m)[G]).most_common(5),"score median",np.nanmedian(sc[G]))
for v in V[1500:1503]: print(v)
