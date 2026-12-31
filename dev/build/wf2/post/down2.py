"""down2.py: what decides whether an odd sum goes up or down? place in the picture (dither) or which row is brighter (weight of the filter not exactly 1/2)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; import pm, numpy as np
T={}; U={}
for rec in ('frame1','frame2','frame3'):
    m=pm.M(rec,None); g=lambda a,h: np.frombuffer(m.rd(0xc0000000+a,0xa00*h),'u1').reshape(h,0xa00)[:,:1280].reshape(h,320,4).astype(int)
    A=g(0x520000,360); B=g(0x610000,180); a=A[180:192:2]; b=A[181:192:2]; r=B[90:96]; d=r*2-(a+b); o=(a+b)&1==1
    print(rec,'odd sums: up when the lower row is brighter',int((d[o&(b>a)]==1).sum()),'of',int((o&(b>a)).sum()),'; up when the upper row is brighter',int((d[o&(a>b)]==1).sum()),'of',int((o&(a>b)).sum()))
    y,x,c=np.nonzero(o)
    for yy,xx,cc in zip(y,x,c):
        k=((yy+90)&3,xx&3,int(b[yy,xx,cc]>a[yy,xx,cc])); T.setdefault(k,[0,0])[int(d[yy,xx,cc]==1)]+=1
print('place (row & 3, column & 3): [down, up] for lower row brighter / upper row brighter')
for y in range(4): print('   ',[ (T.get((y,x,1)),T.get((y,x,0))) for x in range(4)])
