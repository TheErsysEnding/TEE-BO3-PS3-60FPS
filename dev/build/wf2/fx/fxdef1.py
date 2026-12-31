"""fxdef1.py: where are the materials of the effects used? search of pointers in the snapshot"""
from fxlib import *; import numpy as np, fxmat0
S=snap(); R=fxmat0.rows(); M={r[0]:r for r in R}; print(len(R),'materials')
a=S.arr(0x30000000,0x9f00000) if S.ok(0x30000000,0x9f00000) else None
regs=[(b,l) for b,l,_,_ in S.R]; print([('%x'%b,'%x'%l) for b,l in regs][:40])
want=np.array(sorted(M),dtype=np.uint32); hits=[]
for b,l in regs:
    if b>=0xc0000000: continue
    w=np.frombuffer(S.arr(b,l&~3),'>u4'); k=np.nonzero((w>=0x137da40)&(w<0x13a5a40))[0]; v=w[k]; q=np.isin(v,want); hits+=[(b+4*int(i),int(x)) for i,x in zip(k[q],v[q])]
print(len(hits),'pointers'); pickle.dump(hits,open(D+'x/mhits.pkl','wb'))
C=collections.Counter(m for _,m in hits)
for m,r in list(M.items())[:0]: print('%x'%m,r[1],C[m])
import itertools
for ad,m in hits[:0]: pass
Z=[h for h in hits if h[0]>=0x30000000]; print(len(Z),'in the zone memory')
for ad,m in Z[:12]:
    print('%x -> %x %s'%(ad,m,M[m][1])); w=S.words(ad-0x120,0x60); 
    for i in range(0,0x60,8): print('   %+05x '%(4*i-0x120)+' '.join('%08x'%int(x) for x in w[i:i+8]))
    break
