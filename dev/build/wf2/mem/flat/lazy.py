"""lazy.py rec: how small can the stream get?  State is written only when something happens that can use it (draw, clear, program change ...), so values that are written again before the next draw vanish too.
Words per list: as it is / flat (repeated values gone) / lazy (only what a draw can see); runs of neighbouring registers count one header word each"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
import flat
from frame import *
WAIT={0x1800,0x17c8,0x17cc,0x1e98}                 # reports and conditions: need no register state of the drawing
def runs(K):
    n=0; last=None
    for k in sorted(K):
        if last is None or k!=last+1: n+=1
        last=k
    return n
for rec in sys.argv[1:]:
    m=Mem(rec); O=flat.Out(); cur=None; W=collections.Counter(); F=collections.Counter(); Z=collections.Counter(); ZC=collections.Counter(); FC=collections.Counter()
    R={}; dR={}; C={}; dC={}; P={}; dP={}; pend=0
    for li,a,w,V,inc in flat.lists(m):
        if li!=cur: cur=li; O.fresh(); R.clear(); dR.clear(); C.clear(); dC.clear(); P.clear(); dP.clear()
        if li<0: continue
        if isinstance(w,str): W[li]+=w!='jump'; continue
        k=len(V); W[li]+=1+k; r=O.cmd(w,V); F[li]+=sum(1+len(x) for _,x in r); FC[li]+=len(r); me=w&0xfffc
        if me==0x1efc:
            for j in range((k-1)//4): dC[V[0]+j]=V[1+4*j:5+4*j]
        elif me==0x1e9c:
            pend=V[0]
            if k==2: dR[0x1ea0]=V[1]
        elif 0xb80<=me<0xc00:
            for j in range(k//4): dP[pend+j]=V[4*j:4*j+4]
            pend+=k//4
        elif me>=0x2000 or w>>30&1 or any((me+4*j) in flat.ACT for j in range(k)):
            if me not in WAIT:
                x={q for q,v in dR.items() if R.get(q)!=v}; n=runs({q//4 for q in x}); Z[li]+=n+len(x); ZC[li]+=n; R.update(dR); dR.clear()
                x={q for q,v in dC.items() if C.get(q)!=v}; n=runs(x); Z[li]+=2*n+4*len(x); ZC[li]+=n; C.update(dC); dC.clear()
                x={q for q,v in dP.items() if P.get(q)!=v}
                if x: Z[li]+=2+4*len(dP)+len(dP)//8; ZC[li]+=1+len(dP)//8
                P.update(dP); dP.clear()
            Z[li]+=1+k; ZC[li]+=1
        else:
            for j in range(k): dR[me+4*j]=V[j]
    print(rec); LI=sorted(l for l in W if l<18)
    for l in LI: print('  list %2d words %6d flat %6d lazy %6d   commands flat %5d lazy %5d'%(l,W[l],F[l],Z[l],FC[l],ZC[l]))
    print('  sum     words %6d flat %6d lazy %6d   commands flat %5d lazy %5d'%tuple(sum(x[l] for l in LI) for x in (W,F,Z,FC,ZC)))
