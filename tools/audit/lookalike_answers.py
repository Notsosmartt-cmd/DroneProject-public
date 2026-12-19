"""Round R042: what the shirt classifiers answered on the look-alike in another print, arm by arm: all the time it was in view, and while the lock sat on it.   python -I tools/audit/lookalike_answers.py"""
import csv,glob,subprocess,sys,re
from collections import Counter
from math import comb
def box(f):
    o={}
    for it in filter(None,f.split('|')):
        p=it.split(':'); o[p[0]]=p
    return o
def iou(a,b):
    w=min(a[2],b[2])-max(a[0],b[0]); h=min(a[3],b[3])-max(a[1],b[1])
    if w<=0 or h<=0: return 0
    i=w*h; return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i)
for arm in('now','torso2','q3'):
    lock=Counter(); all_=Counter(); tgt=Counter(); big=Counter(); hs=[]
    for p in glob.glob(f'sim/flights/pairs/{arm}/print_*_logs/run_*_vision.csv'):
        for r in csv.DictReader(open(p,newline='')):
            if not r.get('tracks') or not r.get('truth'): continue
            T={}
            for it in filter(None,r['truth'].split('|')):
                q=it.split(':')
                try: T[q[0]]=[float(v) for v in q[2:6]]
                except ValueError: pass
            for i,t in box(r['tracks']).items():
                if t[5]!='1': continue
                x,y,w,h=map(float,t[1:5]); b=[x-w/2,y-h/2,x+w/2,y+h/2]
                o=sorted(((iou(b,q),n) for n,q in T.items()),reverse=True)
                if not o or o[0][0]<.3: continue
                n=o[0][1]; a='target' if float(t[7])>=max(float(t[8]),float(t[9])) else 'not' if float(t[8])>=float(t[9]) else 'cant'
                if n=='crosser_green':
                    all_[a]+=1
                    if h>=200: big[a]+=1
                    if i==r['locked_id']: lock[a]+=1; hs.append(h)
                elif n.startswith('target'): tgt[a]+=1
    f=lambda c:' / '.join(f"{100*c[k]/max(1,sum(c.values())):.1f}" for k in('target','not','cant'))
    hs.sort(); print(f"{arm:7s} target/not/can't tell %: look-alike, all its time {f(all_)} ({sum(all_.values())} pictures); 200 px and taller {f(big)} ({sum(big.values())}); while locked on it {f(lock)} ({sum(lock.values())}, median height {hs[len(hs)//2] if hs else 0:.0f} px); the wearer {f(tgt)}")
def fisher(a,n,b,m):
    k=a+b; N=n+m; P=lambda x: comb(n,x)*comb(m,k-x)/comb(N,k); p0=P(a); return sum(P(x) for x in range(max(0,k-m),min(n,k)+1) if P(x)<=p0+1e-12)
print('chance of a difference this large or larger if the pairs are equal: 4 against 5 of 15', round(fisher(4,15,5,15),2),'; 4 against 6', round(fisher(4,15,6,15),2))
