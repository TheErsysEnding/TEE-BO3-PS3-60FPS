import sys, json, numpy as np, collections
sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from rd import *
m,O=load('frame1'); L=[d for d in O if isinstance(d,D) and d.step==12]
def f32(a): return np.frombuffer(a.astype('>u4').tobytes(),'>f4').astype(np.float32).reshape(a.shape)
for i in list(range(0,14))+[376,379,380,381,890,891,892,893,900,1000,1325,1326,1327,1361,1362,1400,1998,2015,2016,2345,2347,2350,2420,2421]:
    d=L[i]; M=f32(d.C[376:380]); q=f32(d.C[392]); print(i,'rep',[('%x'%r[0],r[1]) for r in d.rep],'idx %x fmt %x'%(d.G[0x181c],d.G[0x1820]),'vb %x f %x'%(d.G[0x1680],d.G[0x1740]),'c392',np.round(q,3),'mat',np.round(M[:3,:3].ravel(),2),'pos',np.round(M[3],1), 'R',d.R[:2],len(d.R))
