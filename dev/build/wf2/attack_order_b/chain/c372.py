import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
import rd, numpy as np
sm=rd.sm; m=sm.M('frame2'); best=None
for h in sm.frame_start(m):
    n=sum(1 for x in sm.walk(m,h))
    if best is None or n>best[0]: best=(n,h)
L=[]; nd=0; calls=[]; last=None; prev=None
for a,me,V in sm.walk(m,best[1]):
    if isinstance(me,str): break
    if prev is not None and not (0<=a-prev<0x400): L.append(('jump',hex(prev),hex(a),nd))
    prev=a
    if me==0x20001: last=V[0]; continue
    x=me&0xffff
    if x==0x1808 and V[0]: nd+=1
    if x==0x1efc and V[0]<=375 and V[0]+(len(V)-1)//4>372: L.append(('vp',hex(a),V[0],['%08x'%q for q in V[1+4*(372-V[0]):1+4*(372-V[0])+16]] if V[0]<=372 else None,nd))
out=[l for l in L if l[0]=='vp']; print(len(out)); 
for l in out[:40]: print(l)
i=[k for k,l in enumerate(L) if l[0]=='jump']
print('chunks'); print([ (l[1],l[2],l[3]) for l in L if l[0]=='jump' and (0x384e0000<=int(l[2],16)<0x38510000)][:60])
