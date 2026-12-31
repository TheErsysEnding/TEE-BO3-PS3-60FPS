"""shotedge.py name i j: do the pixels that differ by more than 2 lie on edges (decision of the edge smoothing), and is every difference by 2 or more small against the local contrast?"""
import sys; import numpy as np
n,i,j=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=np.load('@BO3@/build/wf2/fx/shots/%s_all.npy'%n,mmap_mode='r'); A=np.asarray(a[i]).astype(np.int16); B=np.asarray(a[j]).astype(np.int16)
ch=[c for c in range(A.shape[-1]) if A[...,c].std()>0]; A=A[...,ch]; B=B[...,ch]; d=np.abs(A-B).max(-1); L=A.sum(-1)/len(ch)
P=np.pad(L,1,mode='edge'); W=np.stack([np.roll(np.roll(P,y,0),x,1)[1:-1,1:-1] for y in(-1,0,1) for x in(-1,0,1)]); con=W.max(0)-W.min(0)
Bn=np.pad(B,((2,2),(2,2),(0,0)),mode='edge'); An=np.pad(A,((2,2),(2,2),(0,0)),mode='edge'); lo=np.full(A.shape,999,np.int16); hi=np.full(A.shape,-999,np.int16)
for y in range(-1,2):
    for x in range(-1,2):
        q=An[2+y:2+y+A.shape[0],2+x:2+x+A.shape[1]]; lo=np.minimum(lo,q); hi=np.maximum(hi,q)
inside=((B>=lo-1)&(B<=hi+1)).all(-1)
print(n,i,j,'mean contrast 3x3 of the whole picture %.1f'%con.mean())
for lo_,hi_ in ((1,1),(2,2),(3,4),(5,8),(9,255)):
    m=(d>=lo_)&(d<=hi_); k=int(m.sum())
    if k: print('  difference %d..%d: %5d pixels, contrast around them: median %.1f, smallest %.1f, share with contrast < 8: %.1f %%, new value inside the range of the old 3x3 neighbours: %.1f %%, brightness median %.0f'%(lo_,hi_,k,np.median(con[m]),con[m].min(),100*(con[m]<8).mean(),100*inside[m].mean(),np.median(L[m])))
ys,xs=np.nonzero((d>2)&(con<8)); print('  larger than 2 without an edge:',len(ys),[(int(y),int(x),A[y,x].tolist(),B[y,x].tolist(),round(float(con[y,x]),1)) for y,x in list(zip(ys,xs))[:12]])
