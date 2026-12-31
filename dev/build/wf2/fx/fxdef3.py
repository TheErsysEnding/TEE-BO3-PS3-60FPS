"""fxdef3.py: list of all effect elements of the snapshot: finds the effect definitions (who points to arrays of 0x21c byte elements)"""
from fxlib import *; import numpy as np, fxmat0
S=snap(); R=fxmat0.rows(); M={r[0]:r for r in R}; H=pickle.load(open(D+'x/mhits.pkl','rb')); u=S.u32
el=[a-0xe0 for a,m in H if 0x30000000<=a<0x3a000000 and u(a-4)!=6 and u(a-0x14) and 0x30000000<=u(a-0x10)<0x3a000000]; print(len(el),'elements with one material', '%x %x'%(el[0],el[1]))
E0=set(el); first=sorted(e for e in E0); cand=set()
for e in first:
    for n in range(24): cand.add(e-n*0x21c)
c=np.array(sorted(cand),np.uint32); P=[]
for b,l,_,_ in S.R:
    if b>=0xc0000000: continue
    w=np.frombuffer(S.arr(b,l&~3),'>u4'); k=np.nonzero((w>=0x30000000)&(w<0x3a000000))[0]; q=np.isin(w[k],c); P+=[(b+4*int(i),int(w[i])) for i in k[q]]
print(len(P),'pointers to such arrays'); 
for a,t in P[:3]: print('%x -> %x'%(a,t),'before',' '.join('%08x'%int(x) for x in S.words(a-0x30,24)),S.cs(u(a-0x14),60) if S.ok(u(a-0x14),60) else '')
Z=collections.Counter((a>>24) for a,t in P); print(Z)
if __name__=='__main__': pickle.dump(P,open(D+'x/fxptr.pkl','wb'))
