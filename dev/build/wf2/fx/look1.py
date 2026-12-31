import numpy as np; from PIL import Image
D='@BO3@/build/wf2/fx/shots/'
a=np.array(Image.open(D+'s_alt.png').convert('RGB')).astype(int); b=np.array(Image.open(D+'s_neu.png').convert('RGB')).astype(int); print(a.shape)
q=np.abs(a-b).max(2); y,x=np.nonzero(q>2); print(len(y),x.min(),x.max(),y.min(),y.max())
h=np.histogram2d(y,x,bins=[range(0,721,40),range(0,961,40)])[0].astype(int)
for i,r in enumerate(h):
    if r.any(): print(i*40,[(j*40,int(v)) for j,v in enumerate(r) if v])
x0,x1,y0,y1=300,420,80,230; z=6
c=lambda m:np.repeat(np.repeat(np.clip(m[y0:y1,x0:x1],0,255).astype(np.uint8),z,0),z,1)
Image.fromarray(np.concatenate([c(a*2),c(b*2),c(np.abs(a-b)*8)],1)).save('@BO3@/build/wf2/fx/out/look1.png')
for yy in (115,125,140,150,160,170,185): print(yy,'old',[tuple(a[yy,xx]) for xx in range(330,376,6)],'new-old',[tuple(b[yy,xx]-a[yy,xx]) for xx in range(330,376,6)])
