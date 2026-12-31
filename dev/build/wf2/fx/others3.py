from fxlib import *; import numpy as np
S=snap(); u=S.u32; T={}
for a in (0x32561f64,0x32562180,0x332d32f0,0x333085f8,0x33309d0c):
    for n in range(0,12): T[a-0xe0-n*0x21c]=(a,n)
c=np.array(sorted(T),np.uint32)
for b,l,_,_ in S.R:
    if b>=0xc0000000: continue
    w=np.frombuffer(S.arr(b,l&~3),'>u4'); k=np.nonzero(np.isin(w,c))[0]
    for i in k:
        a=b+4*int(i); t=int(w[i]); q=[int(x) for x in S.words(a-0x1c,20)]; print('%x -> %x'%(a,t),'%x elem %d'%T[t],'name',S.cs(q[0],60) if S.ok(q[0],60) else '%x'%q[0],' '.join('%08x'%x for x in q[:12]))
