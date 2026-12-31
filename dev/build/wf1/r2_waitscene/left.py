"""left.py snap: which waits are left in the figures program with the memory of lines (log of the new program): by place, by reason"""
import sys, collections, shutil, json; from cachetest import *
import numpy as np
from sl import load
import bisect
T = load('entity_offload_spu'); F = sorted({int(T[a][1].split(',')[-1], 16) for a in T if T[a][0] == 'brsl'}); fn = lambda a: F[bisect.bisect_right(F, a) - 1]
s = sys.argv[1]; import os
if not os.path.exists('dma2_%s.bin' % s) or 'new' in sys.argv:
    m, A, w, l, t = one(s, 1, 1, 1); m.close(); shutil.copy('dma.bin', 'dma2_%s.bin' % s)
d = np.fromfile('dma2_%s.bin' % s, '<u4').reshape(-1, 8); by = collections.Counter(); tot = 0; last = None; caller = collections.Counter(); fam = collections.Counter(); reads = []
for c, l, ea, k, pc, r0, r1, cy in d.tolist():
    r0 &= 0x3ffff
    if c == 0xffff: last = None; continue
    if c == 0xfff0:
        if last: by[last] += 1; tot += 1
        last = None; continue
    if c in (0xd0, 0xb4, 0xb0, 0xb8): fam['atomic %x' % c] += 1; continue
    if 0x26080 <= pc < 0x27000: last = ('lines', r0)
    else: last = ('%x' % fn(pc), r0)
    if last: reads.append((last, c, ea, k))
print(s, 'waits', tot, dict(fam)); f2 = collections.Counter()
for (f, r), n in by.items(): f2[f] += n
print('by function', f2.most_common()); 
for f in [x[0] for x in f2.most_common(9)]: print(f, [('%x' % r, n) for (g, r), n in by.most_common() if g == f][:40])
