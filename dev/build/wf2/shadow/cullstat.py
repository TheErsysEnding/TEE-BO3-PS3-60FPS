import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *; import collections
for rec in sys.argv[1:]:
    m=M(rec); C=collections.Counter()
    for o in draws(m,(8,9,12)):
        if isinstance(o,tuple) or not o.prim: continue
        c=o.C[376:380]; w=(c==np.eye(4,dtype='>f4').view('>u4').astype(np.uint32)).all(); k='figure' if skinned(o) else 'world' if w else 'model'
        C[(o.step,k,'mask %x'%o.G.get(0x1ff0,0),'cull on %s face %s front %s'%tuple('%x'%o.G.get(x,0) if x in o.G else '-' for x in (0x183c,0x1830,0x1834)),'poly %s'%o.G.get(0xa60,0) if False else '')]+=1
    for k,v in sorted(C.items()): print(rec,k,v)
