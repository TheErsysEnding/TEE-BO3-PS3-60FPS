"""down4.py: second copy (520000 -> 610000) in the recordings: exact weight of the upper row"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; import pm, numpy as np
P=[]
for rec in ('frame1','frame2','frame3','hf0','hf1'):
    try:
        m=pm.M(rec,None); g=lambda a,h: np.frombuffer(m.rd(0xc0000000+a,0xa00*h),'u1').reshape(h,0xa00)[:,:1280].reshape(h,320,4).astype(int); A=g(0x520000,360); B=g(0x610000,180)
    except Exception as e: print(rec,'not there',str(e)[:80]); continue
    a=A[180:192:2]; b=A[181:192:2]; r=B[90:96]; P.append((a.ravel(),b.ravel(),r.ravel())); d=np.abs(a-b); print(rec,'largest difference of two rows',d.max(),'pairs with more than 40:',int((d>40).sum()))
a,b,r=[np.concatenate(x) for x in zip(*P)]
for k in (0,.01,.1,.25,.5,.75,1,1.25,1.5,2,2.5,3,4):
    w=.5+k/256; q=np.floor(a*w+b*(1-w)+.5); print('upper row %.2f/256: wrong %d of %d'%(128+k,int((q!=r).sum()),len(r)), [(int(x),int(y),int(z)) for x,y,z in zip(a[q!=r][:5],b[q!=r][:5],r[q!=r][:5])])
