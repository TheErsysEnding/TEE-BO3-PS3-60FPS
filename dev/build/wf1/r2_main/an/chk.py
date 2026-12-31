import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); sys.argv = ['x', '0-1']
from reach import *
for a in (0x1bcbfc, 0x1bcb1c, 0x1bcb9c, 0x1a7ad8, 0x1a80dc, 0x9c26c, 0x98e90 + 64): print('%x -> start %x' % (a, start(a) or 0), sorted('%x' % x for x in G.get(start(a), ()))[:20])
print(len(G), sum(len(v) for v in G.values()))
