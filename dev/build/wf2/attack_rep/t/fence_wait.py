import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t'); sys.argv=sys.argv[:1]
from t_fence import *
t=F('r20'); t.stamps=0; g=lambda S:[x for x in nn(S) if not (x[0]==0x1800 and (x[1]&0xffffff)>>4<16)]; sh=lambda L:[tuple('%x'%y if isinstance(y,int) else y for y in z[:6]) for z in L]; W=('WAITS',)
import collections
for which in (None,'final'):
    H=collections.Counter(); ex={}
    for w in range(1700,1860):
        a,r=t.go(which,w); t.chip(a); S=g(t.S); R=S if which is None else strip(S)[0]; H[(len(R),R.count(W))]+=1; ex.setdefault((len(R),R.count(W)),[]).append(w); ex.setdefault(('S',len(R),R.count(W)),R)
    print(which,H,{k:(v[0],v[-1]) for k,v in ex.items() if k[0]!='S'})
    k=max(k for k in H); R=ex[('S',)+k]; B=ex[('S',)+min(H)]
    i=next(i for i,(x,y) in enumerate(zip(R,B)) if x!=y); print('   first difference at item',i,'\n   long :',sh(R[i-4:i+6]),'\n   short:',sh(B[i-4:i+6]))
