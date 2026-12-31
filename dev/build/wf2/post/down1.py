"""down1.py: how does the chip round the mean of two bytes?  rows 180..359 of the first copy (520000, 320x360) and rows 90..179 of the second copy (610000, 320x180) are still in the recordings"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; import pm, numpy as np
for rec in ('frame1','frame2','frame3'):
    m=pm.M(rec,None); g=lambda a,h: np.frombuffer(m.rd(0xc0000000+a,0xa00*h),'u1').reshape(h,0xa00)[:,:1280].reshape(h,320,4).astype(int)
    A=g(0x520000,360); B=g(0x610000,180); s=A[180:192:2]+A[181:192:2]; d=B[90:96]*2-s
    print(rec,'mean of two rows: result*2 - sum:',dict(zip(*[x.tolist() for x in np.unique(d,return_counts=True)])),'odd sums',int((s&1).sum()),'channels',[dict(zip(*[x.tolist() for x in np.unique(d[...,c],return_counts=True)])) for c in range(4)])
