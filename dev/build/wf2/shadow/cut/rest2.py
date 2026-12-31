"""rest2.py file list: the big draws of models that still have the game's own list: why?"""
import sys; B_=sys.argv[1:]; sys.argv=['x']
from cmpcut import *; import collections
m,D,nw,end=run(B_[0],int(B_[1])); T=[]; pa=[V_.w(0x1997400+0xca508),V_.w(0x1a8ac80+0xca508)]; own=[0,0,0]
for q,d in enumerate(D):
    h,x0,n,I,po,C,cull,vp,base=d[:9]; k=n//3; a=(x0&0x7fffffff)+0x30000000
    if any(p<=a<p+0x80000 for p in pa):
        u,inv=np.unique(I[:3*k],return_inverse=True); X,Y,H=corners(d,u); out=np.zeros(k,np.int64); check(X,Y,inv.reshape(-1,3).astype(np.int64),1 if cull else 0,1/64,out); own[0]+=1; own[1]+=k; own[2]+=int((out==0).sum()); continue
    if I is None: continue
    if k<24: continue
    u,inv=np.unique(I[:3*k],return_inverse=True); X,Y,H=corners(d,u); out=np.zeros(k,np.int64); check(X,Y,inv.reshape(-1,3).astype(np.int64),1 if cull else 0,1/64,out); need=int((out==0).sum())
    T.append((k-need,k,need,cull,'%x'%a,'%x'%po,int(u.max()-u.min()),tuple('%.2f'%ff(C[4*379+j]) for j in range(3)),'%.5f'%ff(C[4*392+3]),'vp %x'%d[9]))
T.sort(reverse=True); print('own lists: draws %d triangles %d needed %d'%tuple(own)); print('others with 24 and more: %d draws, %d triangles, %d for nothing'%(len(T),sum(t[1] for t in T),sum(t[0] for t in T)))
for t in T[:45]: print(*t)
