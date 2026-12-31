"""pol.py snap: waits with different rules for emptying the lines at a lock (from the log of the old program)"""
import sys, collections; from dma import read, fn; from patch_sites import SITES
import patch_sites
CO = {0x6b9c, 0x6bb4, 0x6c44, 0x6c58, 0x13024, 0x14334, 0x1433c, 0x1895c, 0x15978, 0x1598c, 0x15594, 0x19378, 0x197c8, 0x9c44, 0x1a50c, 0x8934, 0x8bd8, 0x8e3c, 0x9850, 0x9048, 0x9548, 0x7d5c, 0x7d68, 0x7d74, 0x7d80, 0x7d8c, 0x113ac}
def sim(J, rule, N=64, ways=1, hash=0, more=()):
    w = 0; miss = 0; nl = collections.Counter()
    for n, h, L in J:
        C = [[] for _ in range(N)]; pend = 0
        for c, l, ea, k, pc, r0, r1, cy in L:
            r0 &= 0x3ffff
            if c == 0xfff0:
                if pend: w += 1
                pend = 0; continue
            if c == 0x40 and (r0 in SITES or r0 in more):
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    S = C[(x ^ (x >> 6) * hash) % N]
                    if x in S: S.remove(x); S.append(x)
                    else:
                        S.append(x); miss += 1; w += 1
                        if len(S) > ways: S.pop(0)
                continue
            if c in (0x20, 0x21):
                pend = 1
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    S = C[(x ^ (x >> 6) * hash) % N]
                    if x in S: S.remove(x)
            elif c == 0x40: pend = 1
            elif c == 0xb4:
                f = fn(pc)
                if f in (0x20958, 0x218d8):
                    x = ea >> 7; S = C[(x ^ (x >> 6) * hash) % N]
                    if x in S: S.remove(x)
                elif rule == 'all' or rule == 'not136' and ea >> 7 != 0x2612e00 >> 7 or rule == 'range' and ea >> 7 not in (0x2612e00 >> 7, 0x2612d80 >> 7): C = [[] for _ in range(N)]
                elif rule == 'range' and ea >> 7 == 0x2612d80 >> 7:
                    for S in C: S[:] = [x for x in S if not 0xf05880 >> 7 <= x < 0xf12000 >> 7]
    return w, miss
for s in sys.argv[1:]:
    J = read(s)
    for rule in ('all', 'not136', 'range', 'none'): print(s, rule, [(('%d lines %d ways' % (N, w)) + (' hash' if h else ''), sim(J, rule, N // w, w, h)) for N, w, h in ((64, 1, 0), (128, 1, 0), (256, 1, 0), (128, 2, 0), (64, 1, 1), (128, 1, 1))], flush=True)
