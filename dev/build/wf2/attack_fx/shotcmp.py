"""shotcmp.py name old,new[,new2]: pictures of the REAL console taken by fxshot.py (fx/shots/name_all.npy; order old, new, old, new ...): where and how do they differ (signed, histogram, clusters)"""
import sys; A=sys.argv[1:]; import numpy as np
a=np.load('@BO3@/build/wf2/fx/shots/%s_all.npy'%A[0],mmap_mode='r'); print(A[0],a.shape,a.dtype); a=np.asarray(a); 
a=a.reshape(a.shape[0],-1,a.shape[-1]) if a.ndim==4 and 0 else a
n=a.shape[0]; X=a.astype(np.int16)
def cmp(i,j):
    d=(X[j]-X[i]); m=np.abs(d).max(axis=-1); h=np.bincount(m.ravel(),minlength=6); ys,xs=np.nonzero(m>2); 
    print('%d/%d: pixels by 1: %d, 2: %d, 3: %d, 4: %d, more: %d, largest %d | signed mean %+.5f, of the changed ones %+.3f'%(i,j,h[1],h[2],h[3],h[4],h[5:].sum(),m.max(),d.mean(),d[m>0].mean() if (m>0).any() else 0),end='')
    # clusters: neighbours of a pixel > 2 that are > 2 as well
    M=np.pad(m>2,1); c=sum(np.roll(np.roll(M,dy,0),dx,1) for dy in(-1,0,1) for dx in(-1,0,1))*M; print(' | biggest neighbourhood of pixels > 2: %d of 9'%c.max()); return m
for i in range(n):
    for j in range(i+1,n): cmp(i,j)
