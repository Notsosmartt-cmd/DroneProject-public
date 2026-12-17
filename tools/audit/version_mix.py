"""The look, sizes and mix of two data versions and of the real photos (read only; finding 224).   python -I tools/audit/version_mix.py"""
import csv,glob,random,collections,numpy as np,cv2,sys
random.seed(1)
import os; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')).replace(os.sep,'/')+'/'
SETS={'3.2':R+'sim/shirt_render/synthetic_data/v3.2_2026-12-08_camera_grid/batches/a','3.6':R+'sim/shirt_render/synthetic_data/v3.6.2_2026-12-16_one_job_a_still/batches/first'}
q=lambda a:'%.0f (%.0f-%.0f)'%(np.median(a),*np.percentile(a,[25,75])) if len(a) else '-'
q1=lambda a:'%.2f (%.2f-%.2f)'%(np.median(a),*np.percentile(a,[25,75])) if len(a) else '-'
def look(p):
    im=cv2.imread(p)
    if im is None: return None
    h,w=im.shape[:2]; s=192/max(h,w); im2=cv2.resize(im,(max(1,int(w*s)),max(1,int(h*s))),interpolation=cv2.INTER_AREA)
    hsv=cv2.cvtColor(im2,cv2.COLOR_BGR2HSV); H,S,V=[hsv[...,i].astype(float) for i in range(3)]
    m=(H>=95)&(H<=130)&(S>70)&(V>35)
    g=cv2.cvtColor(im2,cv2.COLOR_BGR2GRAY)
    whole=(g.std()/2.55,g.mean()/2.55,cv2.Laplacian(g,cv2.CV_64F).var())
    if m.sum()<150: return (np.nan,)*4+whole
    return (np.median(H[m])*2,np.median(S[m])/2.55,np.median(V[m])/2.55,np.percentile(V[m],90)/2.55-np.percentile(V[m],10)/2.55)+whole
def top(im):
    s=max(im.shape[:2]); sq=np.full((s,s,3),114,np.uint8); h,w=im.shape[:2]; sq[(s-h)//2:(s-h)//2+h,(s-w)//2:(s-w)//2+w]=im
    t=sq[int(.22*s):int(.50*s),int(.38*s):int(.62*s)]; hsv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV).reshape(-1,3).astype(float);H,Sa,V=hsv[:,0]*2,hsv[:,1]/2.55,hsv[:,2]/2.55
    dark=V<25;pale=(~dark)&(Sa<18);blue=(~dark)&(~pale)&(H>=190)&(H<=260);other=~(dark|pale|blue)
    return ('dark','grey or white','blue','another colour')[int(np.argmax([dark.mean(),pale.mean(),blue.mean(),other.mean()]))]
def show(name,files,sizes=None):
    files=random.sample(files,min(500,len(files))); L=np.array([x for x in map(look,files) if x is not None])
    c=~np.isnan(L[:,0])
    print(f'  {name:34s} n {len(L):4d} | cloth found in {100*c.mean():3.0f}% | hue {q(L[c,0])} sat {q(L[c,1])}% bright {q(L[c,2])}% shade {q(L[c,3])}% | whole crop: contrast {q(L[:,4])}% brightness {q(L[:,5])}% sharpness {q(L[:,6])}')
IDX={}
for n,p in SETS.items():
    rows=[r for r in csv.DictReader(open(p+'/crops/index.csv')) if r['split']=='train']; IDX[n]=rows
    T=[r for r in rows if r['label']=='target' and r['file']]; N=[r for r in rows if r['label']=='not_target' and r['file']]; C=[r for r in rows if r['label']=='cant_tell' and r['file']]
    f=lambda k,rr=T:np.array([float(r[k]) for r in rr if r[k] not in('',None)])
    st=len({(r['scene'],r['still']) for r in rows})
    print(f'\n== version {n}: {st} training stills; crops: target {len(T)}, not target {len(N)}, cannot tell {len(C)}; a still: {len(rows)/st:.1f} people')
    h=np.abs(f('heading_to_camera_deg'))
    print(f'  wearer (target label): size {q(f("side_px"))} px; under 100 px {100*(f("side_px")<100).mean():.0f}%, over 400 px {100*(f("side_px")>400).mean():.0f}% | distance {q(f("distance_m"))} m; under 4 m {100*(f("distance_m")<4).mean():.0f}%, over 11 m {100*(f("distance_m")>=11).mean():.0f}% | camera {q1(f("camera_height_m"))} m up | front/side/back {100*(h<60).mean():.0f}/{100*((h>=60)&(h<120)).mean():.0f}/{100*(h>=120).mean():.0f}%')
    print('  wearer: state',dict(collections.Counter(r['state'] for r in T).most_common(6)),'| worn',dict(collections.Counter((r['worn'] or 'nothing') for r in T).most_common(4)))
    print(f'  print in the crop at 128 px: readable {q(f("readable_128"))} px2; target crops with under 30: {100*(f("readable_128")<30).mean():.0f}%, with none: {100*(f("readable_128")<=0).mean():.0f}%')
    print('  all people: weather',{k:round(100*v/len(rows)) for k,v in collections.Counter(r['weather'] for r in rows).most_common()},'| light',{k:round(100*v/len(rows)) for k,v in collections.Counter(r['light'] for r in rows).most_common()})
    print(f'  drawn on the picture: blur {q1(f("blur_px",rows))} px, noise {q1(f("noise_255",rows))} levels, JPEG quality {q(f("jpeg_q",rows))}, air clearness {q1(f("transmittance",rows))}; under 0.85: {100*(f("transmittance",rows)<.85).mean():.0f}%'+(' | look '+str({k:round(100*v/len(rows)) for k,v in collections.Counter(r.get("look","") for r in rows).most_common()}) if 'look' in rows[0] else '')+(' | shape '+str({k:round(100*v/len(rows)) for k,v in collections.Counter(r.get("shape","") for r in rows).most_common()}) if 'shape' in rows[0] else ''))
    print('  other people (not target): role',{k:round(100*v/len(N)) for k,v in collections.Counter(r['role'] for r in N).most_common(8)})
    fs=random.sample([p+'/crops/train/not_target/'+r['file'] for r in N],min(700,len(N))); c=collections.Counter(top(cv2.imread(x)) for x in fs); print('  other people, top colour seen:',{k:round(100*v/sum(c.values())) for k,v in c.most_common()})
    show('wearer crops, all',[p+'/crops/train/target/'+r['file'] for r in T])
    show('wearer crops, 150-400 px',[p+'/crops/train/target/'+r['file'] for r in T if 150<=float(r['side_px'])<=400])
    show('other people, 150-400 px',[p+'/crops/train/not_target/'+r['file'] for r in N if 150<=float(r['side_px'])<=400])
    if n=='3.6':
        for j in ('core','close','back','beside','cover','pose'):
            tj=[r for r in T if r['job']==j]; print(f'   job {j:6s}: stills {len({(r["scene"],r["still"]) for r in rows if r["job"]==j})}, wearer crops with a firm label {len(tj)}, size {q(f("side_px",tj))} px')
print('\n== real (reference only, read, not copied)')
RR=[r for r in csv.DictReader(open(R+'sources/downloads/real_2026-12-12/crops/index.csv'))]
for lab,nm in (('target','wearer, labelled target'),('not_target','other people')):
    for lo,hi,t in ((0,1e9,'all'),(150,400,'150-400 px')):
        show(f'real 12-12 {nm}, {t}',[R+f'sources/downloads/real_2026-12-12/crops/test/{lab}/'+r['file'] for r in RR if r['label']==lab and r['who']==('wearer' if lab=='target' else 'other') and lo<=float(r['height'])<=hi])
ht=np.array([float(r['height']) for r in RR if r['label']=='target']); print(f'  real wearer size {q(ht)} px; under 100 px {100*(ht<100).mean():.0f}%, over 400 px {100*(ht>400).mean():.0f}%')
