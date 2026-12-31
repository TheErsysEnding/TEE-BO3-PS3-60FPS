"""vplist.py rec steps: vertex programs per step: number of draws, attributes, kind of the caster, constants read"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
rec=sys.argv[1]; ST=tuple(int(x) for x in sys.argv[2].split(',')); m=M(rec); C=collections.Counter(); E={}
for o in draws(m,ST):
    if isinstance(o,tuple) or not o.prim: continue
    c=o.C[376:380]; w=(c==np.eye(4,dtype='>f4').view('>u4').astype(np.uint32)).all(); k='figure' if skinned(o) else 'world' if w else 'model'
    at=''.join('%d:%d/%d '%(j,o.G.get(0x1740+4*j,2)&15,o.G.get(0x1740+4*j,2)>>4&15) for j in range(16) if o.G.get(0x1740+4*j,2)>>4&15)
    C[(o.step,hex(o.vp),k,hex(o.G.get(0x1ff0,0)),at)]+=1; E[o.vp]=o
for k,v in sorted(C.items()): print(k,v)
