"""lamps2.py: lamp lists of the snapshot, big draws with the plain program: which test throws a triangle away"""
import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/shadow/cut')
from cmpcut import *; import collections
S=collections.Counter(); st={}
for t in (25,26,27,28):
    m,D,nw,end=run('@BO3@/build/wf2/shadow/cut/run/out/new_%d_0.bin'%t,t); c=[[ff(D[0][5][4*(372+i)+j]) for j in range(4)] for i in range(4)]; far=1/(1-1/c[3][2]) if c[3][2]!=1 else 0; print(t,'near/far from z:',c[3][2],'far about %.1f'%(c[3][2]/(c[3][2]-1)))
    for d in D:
        h,x0,n,I,po,C,cull,vp,base=d[:9]; k=n//3
        if n<72 or d[9] not in (0x304e7950,0x31ba12f0): continue
        u,inv=np.unique(I[:3*k],return_inverse=True); X,Y,H=corners(d,u); w=H[:,3].astype(float); hx=H[:,0].astype(float); hy=H[:,1].astype(float); hz=H[:,2].astype(float); T=inv.reshape(-1,3); good=(w[T]>8).all(1)
        X=X-256+256; out=np.zeros(k,np.int64); check(np.where(w>8,X,0),np.where(w>8,Y,0),T.astype(np.int64),1 if cull else 0,1/64,out); x=X[T]; y=Y[T]; off=(x.max(1)<-.1)|(x.min(1)>512.1)|(y.max(1)<-.1)|(y.min(1)>512.1)
        behind=(w[T]<0).all(1); farz=(hz[T]<0).all(1); planes=((hx-w)[T]>0).all(1)|((-hx-w)[T]>0).all(1)|((hy-w)[T]>0).all(1)|((-hy-w)[T]>0).all(1)
        det=(hx[T[:,0]]*(hy[T[:,1]]*w[T[:,2]]-hy[T[:,2]]*w[T[:,1]])-hy[T[:,0]]*(hx[T[:,1]]*w[T[:,2]]-hx[T[:,2]]*w[T[:,1]])+w[T[:,0]]*(hx[T[:,1]]*hy[T[:,2]]-hx[T[:,2]]*hy[T[:,1]]))
        for i in range(k):
            if good[i]: key='good: '+('away' if out[i]==1 else 'outside' if off[i] else 'no centre' if out[i]==2 else 'beyond far' if farz[i] else 'needed')
            else: key='near: '+('behind' if behind[i] else 'outside planes' if planes[i] else 'beyond far' if farz[i] else 'away by det' if det[i]>0 and cull else 'needed')
            S[key]+=1
print(S)
