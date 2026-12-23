import csv,glob,statistics as st
for a,w in (("before",2.5),("s25",2.5),("s30",3.0),("s35",3.5),("s40",4.0)):
    cut=[];none=[];D=[];H=[]
    for f in glob.glob(f"/home/user/fast_sim/out/standoff/{a}/*.csv"):
        if f.endswith(("_node.csv","_vision.csv")): continue
        R=list(csv.DictReader(open(f)))
        if not R: continue
        t0=float(R[0]["t"])
        for x in R[::3]:
            if float(x["t"])<t0+20: continue
            c=float(x["cut"] or 0); cut.append(c>=0.5); none.append(x["x1"]=="" or c>=0.95); D.append(float(x["distance"])); H.append(float(x["height"]))
    near=[c for c,d in zip(cut,D) if d<3.0]
    print("%-6s more than half cut off %4.1f%% (when nearer than 3 m: %4.1f%% of %d) | under 2.5 m true %4.1f%% | under 3.0 m %4.1f%%"%(a,100*st.mean(cut),100*st.mean(near) if near else 0,len(near),100*sum(d<2.5 for d in D)/len(D),100*sum(d<3.0 for d in D)/len(D)))
