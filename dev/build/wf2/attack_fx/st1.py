"""st1.py rec: chip state of the effect draws (step 36 and wherever a program of the 8 templates is used)"""
import sys; A=sys.argv[1:] or ['frame3']; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *; import collections
for rec in A:
    m=M(rec); C=collections.Counter(); W=(0x208,0x220,0x1fec,0x304,0x308,0x30c,0x310,0x314,0x318,0x31c,0x320,0x324,0x1d60,0x370,0x36c)
    for d in draws(m,[36]):
        if not d.prim: continue
        C[tuple('%x'%d.G.get(w,0xdeadbeef) if w!=0x1d60 else '%x'%(d.G.get(w,0)&0xff0000ff) for w in W)]+=1
    print(rec,['%x'%w for w in W])
    for k,v in C.most_common(): print(v,k)
