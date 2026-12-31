"""jumps.py rec: jumps, calls and returns of the command stream per step (every one lets the chip's reader start again: 460 cycles = 0.92 us at 500 MHz, measured with cmdbench)"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/mem')
from frame import *
rec=sys.argv[1]; m=Mem(rec); H=starts(m); base,slot=m.h[14],m.h[15]; st=-1
J=collections.Counter(); C=collections.Counter(); Rt=collections.Counter(); X=collections.Counter(); D=collections.Counter(); T=collections.defaultdict(collections.Counter); steps=[]
u=m.u; a=H[0]; ret=[]; n=0
while n<4000000:
    n+=1; w=u(a)
    if w is None: print('missing at %x'%a); break
    if w&0xe0000003==0x20000000 or w&3==1:
        t=m.base+(w&0x1ffffffc if w&3==0 else w&0xfffffffc)
        if t==a: break
        J[st]+=1; a=t; continue
    if w&3==2:
        t=m.base+(w&0x1ffffffc); C[st]+=1; T[st][t]+=1
        if u(t) is None: X[st]+=1; a+=4; continue
        ret.append(a+4); a=t; continue
    if w==0x20000:
        if not ret: break
        Rt[st]+=1; a=ret.pop(); continue
    c=w>>18&0x7ff; me=w&0xfffc
    if not c: a+=4; continue
    if me==0x1800:
        v=u(a+4); q=((v&0xffffff)>>4)-base-slot*96
        if 0<=q<96: st=q//2 if q%2==0 else -1-q//2 if 0 else st
        if 0<=q<96 and q%2==0: steps.append(st)
    if me==0x1808 and u(a+4)==0: D[st]+=1
    a+=4+4*c
print(rec,'jumps',sum(J.values()),'calls',sum(C.values()),'(target not in the record:',sum(X.values()),') returns',sum(Rt.values()))
for s in sorted(set(J)|set(C)):
    k=J[s]+2*C[s]; print('  step %3d: draws %5d jumps %4d calls %4d (different targets %4d) = %.3f ms if nothing hides them'%(s,D[s],J[s],C[s],len(T[s]),k*0.92e-3))
