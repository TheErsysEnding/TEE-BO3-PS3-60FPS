"""who writes the memory of the colour cube (2e50000, 32x1024 ARGB8): all targets of all draws/clears and all transfers in the recordings"""
import sys; sys.argv = ['x']
from pm import *; import collections
LO, HI = 0x2e50000, 0x2e50000 + 32 * 1024 * 4
for r in ('hf0', 'hf1', 'frame1'):
    m = M(r, None); T = collections.Counter(); tr = collections.Counter()
    for a, st, k, G, x in full(m):
        if k in ('DRAW', 'CLEAR'):
            w = G.get(0x200, 0) >> 16; h = G.get(0x204, 0) >> 16; p = (G.get(0x20c, 0) & 0xffff) or 0; o = G.get(0x210, 0); z = G.get(0x214, 0); zp = G.get(0x22c, 0); loc = G.get(0x194, 0)
            for nm, base, pt in (('col', o, p), ('z', z, zp)):
                b1 = base + pt * h
                if base < HI and b1 > LO: T[(st[-1] if st else None, k, nm, '%x' % base, '%dx%d' % (w, h), '%x' % pt)] += 1
    print(r, dict(T))
    start = best(m); D = collections.Counter()
    for a, me, V in walk(m, start):
        if isinstance(me, str): break
        if me >= 0x20000: continue
        s = (me & 0xffff) >> 13; x = me & 0x1fff
        if s: D[(s, '%x' % x)] += 1
    print('   other engines:', dict(D))
