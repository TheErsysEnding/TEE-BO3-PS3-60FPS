"""pend.py: transfers that nobody has waited for when a cached read place starts (the old read waited for them too)"""
import sys, collections
from dma import read, fn
from patch_sites import SITES
for s in sys.argv[1:]:
    J = read(s); P = collections.Counter(); W = collections.Counter(); Q = collections.Counter(); tags = collections.Counter()
    for n, h, L in J:
        pend = {}
        for c, l, ea, k, pc, r0, r1, cy in L:
            r0 &= 0x3ffff
            if c == 0xfff0: W[(l, ea)] += 1; pend = {}; continue
            f = fn(pc)
            if c in (0x40, 0x41, 0x44, 0x20, 0x21, 0x24):
                if r0 in SITES and pend: P[(hex(r0),) + tuple(sorted(pend))] += 1
                pend[(hex(c), hex(f), hex(r0))] = 1
            elif c == 0xb4 and pend: Q[(hex(f), hex(r0)) + tuple(sorted(pend))] += 1
        if pend: print('job', n, 'ends with', pend)
    print(s, 'cached reads with something still running:', P.most_common(20)); print('  masks / modes of the waits', W.most_common(10)); print('  atomic operations with something running', Q.most_common(20))
