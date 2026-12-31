"""fxprog.py rec: the different pixel programs of the sprite draws in step 36: which pictures, blend state, and the program as text (address in the chip's memory)"""
import sys; REC = sys.argv[1]; sys.argv = ['trim3.py', REC]
from trim3 import *
import collections
from fpdis import dec
m, D = draws(REC); S = collections.OrderedDict()
for d in D:
    G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0)
    if f0 & 0xffff != 0x2842 or o0 >> 31 or len(d['I']) % 6: continue
    p = G.get(0x8e4, 0); a = (m.h[5] if p & 3 == 1 else 0x30000000) + (p & ~3); b = None
    for n in (0x1000, 0x800, 0x400, 0x200, 0x100):
        b = m.b(a, n)
        if b: break
    if not b: print('no program', hex(p)); continue
    L = dec(b)[0]; k = '\n'.join(L); q = S.setdefault(k, [collections.Counter(), set(), 0, '%x' % p]); q[0]['%x' % (G[0x1a00] & 0x0fffffff)] += len(d['I']) // 6; q[1].add(tuple('%x' % G.get(r, 0) for r in (0x310, 0x314, 0x318, 0x31c, 0x304, 0x1d60, 0xa70, 0xa6c))); q[2] += 1
for i, (k, q) in enumerate(S.items()): print('=== program %d (%s), draws %d, sprites per picture %s, state (blend, sf, df, eq, alpha test, control, z write, z func) %s\n%s' % (i, q[3], q[2], dict(q[0]), sorted(q[1]), k))
