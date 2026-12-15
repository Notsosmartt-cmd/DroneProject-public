from info import *
from PIL import Image,ImageDraw
for n,ids,guess in [('Fourth',range(18,24),-100),('Fifth',range(24,31),-27),('Sixth',range(31,35),-55)]:
 db=np.load(n+'/audio.npy');ts=np.arange(len(db))/20
 ls=[load(i) for i in ids]
 def score(off):
  x=ts*0
  for _,b,u in ls:
   m=np.nan_to_num(np.stack([b.m1,b.m2,b.m3,b.m4])).mean(0)
   x+=np.interp(ts-off-u.start_timestamp/1e6,b.t,m*(1-b.kill),left=0,right=0)
  return np.corrcoef(x,db)[0,1]
 off=max(np.arange(guess-5,guess+5,.05),key=score)
 print(n,round(off,2),score(off))
 out=Image.new('RGB',(256*6,144*(len(ls)+int(n=='Sixth')*2)))
 for j,(_,b,u) in enumerate(ls):
  start=off+u.start_timestamp/1e6;k=b.t[b.kill>0][0]
  print(ids[j],round(start,2),round(start+k,2), ' '.join(str(round(v)) for v in db[round((start+k)*20)-10:round((start+k)*20)+15:2]))
  for h,t in enumerate(np.linspace(start+3,start+k+.6,18 if k>30 else 6)):
   z=int(t);l=z%5*256;v=z//5%5*144
   im=Image.open(n+f'/sheet{z//25+1:02d}.jpg').crop((l,v,l+256,v+144));ImageDraw.Draw(im).text((1,1),f'{ids[j]} {z}.5',fill='yellow',stroke_width=1,stroke_fill='black')
   out.paste(im,(h%6*256,(j+h//6)*144))
 out.save(n+'/overview.jpg',quality=91)
