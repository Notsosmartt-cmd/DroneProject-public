"""Who each shirt model accepts and misses on the real photos of 2026-12-12, from the saved answers (finding 224).   python -I tools/audit/real_accepts.py [NAME ...]
NAME: scoreboard entries in place of finding 224's four; the first two are compared crop by crop at the end where finding 224 did."""
import os
import csv,sys,collections,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv
S=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')).replace(os.sep,'/')+'/sim/shirt_render/runs/audit/scoreboard/'
folder='sources/downloads/real_2026-12-12/crops'
paths,kind,group=cv.crops(folder)
rows=[r for r in csv.DictReader(open(cv.REPO/folder/'index.csv',encoding='utf-8')) if r['file'] and r['split']=='test' and r['label'] in('target','not_target','cant_tell')]
assert len(rows)==len(paths)
def top(im):
    s=max(im.shape[:2]); sq=np.full((s,s,3),114,np.uint8); h,w=im.shape[:2]; sq[(s-h)//2:(s-h)//2+h,(s-w)//2:(s-w)//2+w]=im
    t=sq[int(.22*s):int(.50*s),int(.38*s):int(.62*s)]; hsv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV).reshape(-1,3).astype(float);H,Sa,V=hsv[:,0]*2,hsv[:,1]/2.55,hsv[:,2]/2.55
    dark=V<25;pale=(~dark)&(Sa<18);blue=(~dark)&(~pale)&(H>=190)&(H<=260);other=~(dark|pale|blue)
    return ('dark','grey or white','blue','another colour')[int(np.argmax([dark.mean(),pale.mean(),blue.mean(),other.mean()]))]
col=np.array([top(cv2.imread(str(p))) for p in paths])
clip=np.array([{'IMG_2642':'park','IMG_2643':'playground','IMG_2645':'parking lot'}.get(r['video'],'mall') for r in rows])
ht=np.array([float(r['height']) for r in rows]); ov=np.array([float(r['overlap'] or 0) for r in rows]); hid=np.array([r['hidden_by_object']=='1' for r in rows]); edge=np.array([r['edge']=='1' for r in rows])
W,O=kind==1,kind==0
print('real 12-12: wearer',W.sum(),'other',O.sum(),'| others by top:',dict(collections.Counter(col[O])))
def load(n): return [np.load(f'{S}{n}/answers_seed{i}.npz') for i in range(1,6)]
M={'version 3.2 (cls_p_base)':load('cls_p_base_192'),'with 3.6 (cls_p_all)':load('cls_p_all_192'),'with 3.6, averaged':load('cls_p_all_soup4_192'),'3.2 averaged':load('cls_p_base_soup4_192')} if len(sys.argv)<3 else {n:load(n) for n in sys.argv[1:]}
def cut_of(z,rate=.02):
    o=np.sort(z['val other'])[::-1]; return o[int(rate*len(o))]
R={}
for n,Z in M.items():
    acc=np.mean([z['real 12-12']>cut_of(z) for z in Z],0); R[n]=acc
    print(f'\n{n}: own cut-off (2% of validation others): finds {100*acc[W].mean():.0f}% of the wearer, accepts {100*acc[O].mean():.1f}% of others | answers of the wearer: median {np.median([np.median(z["real 12-12"][W]) for z in Z]):.2f}; of others over 0.5: {100*np.mean([ (z["real 12-12"][O]>.5).mean() for z in Z]):.1f}%')
    print('   others accepted, by their top: '+'; '.join(f'{c} {100*acc[O&(col==c)].mean():.1f}% of {int((O&(col==c)).sum())}' for c in ('blue','dark','grey or white','another colour')))
    print('   others accepted, by place: '+'; '.join(f'{c} {100*acc[O&(clip==c)].mean():.1f}% of {int((O&(clip==c)).sum())}' for c in ('mall','park','playground','parking lot') if (O&(clip==c)).sum()))
    print('   others accepted: box overlaps another person by over 20%%: %.1f%% of %d; not: %.1f%%'%(100*acc[O&(ov>.2)].mean(),(O&(ov>.2)).sum(),100*acc[O&(ov<=.2)].mean()))
    print('   wearer found, by place: '+'; '.join(f'{c} {100*acc[W&(clip==c)].mean():.0f}% of {int((W&(clip==c)).sum())}' for c in ('mall','park','playground','parking lot')))
    print('   wearer found, by size: '+'; '.join(f'{a}-{b} px {100*acc[W&(ht>=a)&(ht<b)].mean():.0f}% of {int((W&(ht>=a)&(ht<b)).sum())}' for a,b in ((0,150),(150,400),(400,9999))))
    print('   wearer found: overlapped by somebody %.0f%% of %d, hidden by an object %.0f%% of %d, cut by the edge %.0f%% of %d, none of these %.0f%%'%(100*acc[W&(ov>.2)].mean(),(W&(ov>.2)).sum(),100*acc[W&hid].mean(),(W&hid).sum(),100*acc[W&edge].mean(),(W&edge).sum(),100*acc[W&~hid&~edge&(ov<=.2)].mean()))
a,b=list(R.values())[:2]
print('\nat equal wrong accepts (2% of the REAL others), found by size:')
for n,Z in M.items():
    f=[]
    for z in Z:
        p=z['real 12-12']; c=np.sort(p[O])[::-1][int(.02*O.sum())]; f.append(p>c)
    f=np.mean(f,0); print('  %-26s all %.0f%% | '%(n,100*f[W].mean())+'; '.join(f'{x}-{y} px {100*f[W&(ht>=x)&(ht<y)].mean():.0f}%' for x,y in ((0,150),(150,400),(400,9999)))+' | '+'; '.join(f'{c} {100*f[W&(clip==c)].mean():.0f}%' for c in ('mall','park','playground','parking lot'))+' | others let in, by top: '+'; '.join(f'{c} {100*f[O&(col==c)].mean():.1f}%' for c in ('blue','dark','grey or white','another colour')))
