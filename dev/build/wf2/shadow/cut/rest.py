"""rest.py file list: which triangles are still in the list that never give a texel, by kind of draw"""
import sys; B_=sys.argv[1:]; sys.argv=['x']
from cmpcut import *; import collections
m,D,nw,end=run(B_[0],int(B_[1])); T=collections.defaultdict(lambda:[0,0,0,0,0]); big=[]
for q,d in enumerate(D):
    h,x0,n,I,po,C,cull,vp,base=d[:9]; k=n//3; kind='own list' if (x0&0x7fffffff)+0x30000000>=V_.w(0x1997400+0xca508) and x0>>31 else ('chip memory' if not x0>>31 else 'main'); W=np.array([[ff(C[4*(376+i)+j]) for j in range(3)] for i in range(3)]); ident=np.array_equal(W,np.eye(3)) and all(C[4*379+j]==0 for j in range(3))
    kind+=' world' if ident else ' model'; b='<24' if k<24 else '24..71' if k<72 else '72..' ; t=T[(kind,b,'cull %x'%(cull&1),'tri16' if I is not None else '32')]; t[0]+=1; t[1]+=k
    if I is None or not po>>31: t[3]+=k; continue
    u,inv=np.unique(I[:3*k],return_inverse=True); X,Y,H=corners(d,u); out=np.zeros(k,np.int64)
    if not np.allclose(H[:,3],1): 
        t[4]+=k; continue
    check(X,Y,inv.reshape(-1,3).astype(np.int64),1 if cull else 0,1/64,out); t[2]+=int((out==0).sum())
for k,v in sorted(T.items(),key=lambda x:-x[1][1]): print('%-50s draws %5d triangles %6d, needed %6d, not looked at %d, perspective %d'%(' '.join(k),*v))
print(sum(v[1] for v in T.values()))
