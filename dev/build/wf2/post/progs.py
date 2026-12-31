"""progs.py step[,step]: the pixel programs of the draws of these steps in frame1, disassembled once each"""
from pm import *; import fpdis
m = M('frame1', None); W = set(int(x) for x in sys.argv[1].split(',')); seen = set()
for a, st, kind, G, x in full(m):
    if kind != 'DRAW' or not st or st[-1] not in W: continue
    p = G[0x8e4]; ad = (0xc0000000 if p & 3 == 1 else 0x30000000) + (p & ~3)
    if (ad, G[0x1d60]) in seen: continue
    seen.add((ad, G[0x1d60])); b = m.rd(ad, 4096)
    r = fpdis.dec(b); L = r[0]
    print('== FP %x ctl %x target %x: %d instr' % (ad, G[0x1d60], G[0x210], len(L)));
    for i in range(16):
        o = 0x1a00 + 32 * i
        if G.get(o + 12, 0) >> 31: print('   tex%d' % i, ' '.join('%08x' % G.get(o + 4 * k, 0) for k in range(8)), 'c3 %08x' % G.get(0x1840 + 4 * i, 0))
    print('\n'.join(str(y) for y in L))
