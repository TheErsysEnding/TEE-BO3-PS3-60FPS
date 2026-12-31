"""down3.py: first copy (f80000 -> 520000) on the real chip against the calculated scene of frame1: which weights of the two rows fit best, which column is read"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; import pm, numpy as np
S=np.fromfile('@BO3@/build/wf2/post/sim/scene_f80000.raw',np.uint8).reshape(720,1024,4)[:,:960].astype(int)
m=pm.M('frame1',None); A=np.frombuffer(m.rd(0xc0520000,0xa00*360),'u1').reshape(360,0xa00)[:,:1280].reshape(360,320,4).astype(int)[180:192]
for order in ('same','swapped'):
    s=S if order=='same' else S[...,::-1]; a=s[360:384:2]; b=s[361:384:2]
    for col in (0,1,2): print(order,'column',col,'mean difference',np.abs((a[:,col::3]+b[:,col::3])/2-A)[...,:].mean(axis=(0,1)).round(3))
s=S[...,::-1]; e0=np.abs((S[360:384:2,1::3]+S[361:384:2,1::3])/2-A).mean(); e1=np.abs((s[360:384:2,1::3]+s[361:384:2,1::3])/2-A).mean(); s=S if e0<e1 else s
a=s[360:384:2,1::3]; b=s[361:384:2,1::3]; c0=s[360:384:2,0::3]; c2=s[360:384:2,2::3]; o=(a+b)&1==1; E=A*2-(a+b)
print('sum odd: difference 2*r - (a+b) when lower brighter',np.unique(E[o&(b>a)],return_counts=True),'upper brighter',np.unique(E[o&(a>b)],return_counts=True)); print('sum even:',np.unique(E[~o],return_counts=True))
for k in range(-4,5):
    w=.5+k/256; r=np.floor(a*w+b*(1-w)+.5); print('weight of the upper row %d/256:'%(128+k),'equal %.4f'%((r==A).mean()),'odd sums only %.4f'%((r==A)[o].mean()))
