"""lamps.py: lists 25..28 of the snapshot: which triangles never give a texel (perspective), by kind of draw"""
import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/cut')
from cmpcut import *; import collections
T=collections.defaultdict(lambda:np.zeros(8,int))
for t in (25,26,27,28):
    m,D,nw,end=run('@BO3@/build/wf2/shadow/cut/run/out/new_%d_0.bin'%t,t); d=D[0]; print(t,len(D),sum(x[2]//3 for x in D),'viewport',['%.1f'%ff(v) for v in d[7]],'c372..375',[['%.5f'%ff(d[5][4*(372+i)+j]) for j in range(4)] for i in range(4)])
    for d in D:
        h,x0,n,I,po,C,cull,vp,base=d[:9]; k=n//3; e=T[('%x'%d[9],'72+' if n>=72 else '<72')]; e[0]+=1; e[1]+=k
        if I is None: e[7]+=k; continue
        u,inv=np.unique(I[:3*k],return_inverse=True); X,Y,H=corners(d,u); w=H[:,3]; inv=inv.reshape(-1,3); ok=(w[inv]>8).all(1); ox,oy=ff(vp[2]),ff(vp[3]); X=X-ox+256; Y=Y-oy+256
        out=np.zeros(k,np.int64); check(np.where(w>8,X,0),np.where(w>8,Y,0),inv.astype(np.int64),1 if cull else 0,1/64,out); x=X[inv]; y=Y[inv]; off=(x.max(1)<-.1)|(x.min(1)>512.1)|(y.max(1)<-.1)|(y.min(1)>512.1)
        e[2]+=int((~ok).sum()); e[3]+=int((ok&(out==1)).sum()); e[4]+=int((ok&(out!=1)&off).sum()); e[5]+=int((ok&(out==2)&~off).sum()); e[6]+=int((ok&(out==0)&~off).sum())
print('program, size: draws, triangles, near the lamp, away, outside, no centre, needed, not looked at')
for k,v in sorted(T.items(),key=lambda x:-x[1][1]): print(k,*v)
