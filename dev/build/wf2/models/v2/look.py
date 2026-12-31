"""look.py rec step [first] [n]: the draws of a step with matrix, record numbers, buffers"""
import sys, collections, numpy as np
sys.dont_write_bytecode = True
from lib import *
rec, st = sys.argv[1], int(sys.argv[2]); a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; n = int(sys.argv[4]) if len(sys.argv) > 4 else 20
m, L = load(rec, st); print(len(L), 'draws')
last = None
for d in L[a:a + n]:
    G = d.G; q = sum(c for f, c in d.R)
    at = ['%d:%x/%x' % (k, G.get(0x1680 + 4 * k, 0), G.get(0x1740 + 4 * k, 2)) for k in range(16) if (G.get(0x1740 + 4 * k, 2) >> 4 & 15)]
    ch = [i for i in range(512) if last is None or (last.C[i] != d.C[i]).any()]
    print('%4d @%x prim %d idx %x/%x first %d n %d parts %d words %d vp %x fp %x cond %s rep %s attr %s' % (d.no, d.addr, d.prim, G.get(0x181c, 0), G.get(0x1820, 0), d.R[0][0], q, len(d.R), d.words, d.vp, G.get(0x8e4, 0), d.cond and hex(d.cond), [hex(r[0]) for r in d.rep], ' '.join(at)))
    print('       changed constants', ch if len(ch) < 40 else len(ch), 'c392', sm.f32(d.C[392, 0]), sm.f32(d.C[392, 1]), sm.f32(d.C[392, 2]), sm.f32(d.C[392, 3]), 'cull', hex(G.get(0x183c, 0)), hex(G.get(0x1830, 0)), 'mask', hex(G.get(0x1ff0, 0)))
    last = d
