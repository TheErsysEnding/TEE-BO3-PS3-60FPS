"""which draws of the picture have a shadow map bound as texture, with which state"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M(sys.argv[1]); C=collections.Counter(); X={}
for o in draws(m,tuple(range(48))):
    if isinstance(o,tuple) or not o.prim: continue
    for u in range(16):
        b=0x1a00+32*u
        if o.G.get(b+12,0)>>31 and 0x1780000<=o.G.get(b,0)<0x23c0000: k=(o.step,u,'%x'%o.G[b],'fmt %x'%o.G[b+4],'addr %x'%o.G[b+8],'filt %x'%o.G[b+20],'size %x'%o.G[b+24],'pitch %x'%o.G.get(0x1840+4*u,0)); C[k]+=1
for k,v in sorted(C.items()): print(v,k)
