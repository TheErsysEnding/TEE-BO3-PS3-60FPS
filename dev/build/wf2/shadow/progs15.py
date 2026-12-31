"""progs15.py rec: pixel programs of the picture that read the sun shadow map (unit with 01bb0000), how many draws; writes the most used ones as text"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
m=M(sys.argv[1]); C=collections.Counter(); U={}
for o in draws(m,(15,16,17,22,31)):
    if isinstance(o,tuple) or not o.prim: continue
    for u in range(16):
        b=0x1a00+32*u
        if o.G.get(b+12,0)>>31 and o.G.get(b,0) in (0x1bb0000,0x17b0000): C[(o.G.get(0x8e4,0),'%x'%o.G[b],u)]+=1; U[o.G.get(0x8e4,0)]=o
for k,v in C.most_common(25): print(v,'%x'%k[0],k[1:],'step',U[k[0]].step)
