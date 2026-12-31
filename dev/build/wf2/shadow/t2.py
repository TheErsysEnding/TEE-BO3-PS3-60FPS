import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M('frame1'); C=collections.Counter()
for o in draws(m,(15,17,31)):
    if isinstance(o,tuple) or not o.prim: continue
    for u in (12,14):
        b=0x1a00+32*u
        if o.G.get(b+12,0)>>31 and 0x1780000<=o.G.get(b,0)<0x23c0000: C[(o.step,u,'ctl0 %x'%o.G[b+12],'remap %x'%o.G[b+16],'filt %x'%o.G[b+20],'bord %x'%o.G.get(b+28,0))]+=1
print(C)
import json; J=json.load(open('@BO3@/build/wf2/shadow/sim/s1.json')); print(type(J), list(J)[:10] if isinstance(J,dict) else J[0])
