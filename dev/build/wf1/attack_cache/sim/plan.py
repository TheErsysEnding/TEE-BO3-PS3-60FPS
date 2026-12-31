"""waits left with: small readers at all sites cached (1 way, 256 lines, emptied when a lock is taken), chosen block reads cached too, a second bank for sites that read constants of the picture (emptied only at the start of a job)"""
import sys, collections
from dma import read, fn
from dmac2 import LOCK
RD = (0x1f518, 0x1f5a0, 0x1f640, 0x1f6d8, 0x1f770)
BL = {0x12e28, 0x1304c, 0x12d80, 0x12d98, 0x12d68, 0xbb78, 0xbb90, 0x183b4, 0x183cc, 0x16850, 0x16930, 0x1a230}
CO = {0x6b9c, 0x6bb4, 0x6c44, 0x6c58, 0x13024, 0x14334, 0x1433c, 0x1895c, 0x15978, 0x1598c, 0x15594, 0x19378, 0x197c8, 0x9c44, 0x1a50c, 0x8934, 0x8bd8, 0x8e3c, 0x9850, 0x9048, 0x9548, 0x7d5c, 0x7d68, 0x7d74, 0x7d80, 0x7d8c, 0x8b, 0x113ac}
def sim(J, small=None, block=BL, const=CO, sets=256, csets=32, lock=1):
    w = w0 = 0; per = []; by = collections.Counter(); hits = 0; T0 = []
    for n, h, L in J:
        C = [0] * sets; K = [0] * csets; s = w; s0 = w0; pend = 0
        for c, l, ea, k, pc, r0, r1, cy in L:
            r0 &= 0x3ffff; f = fn(pc)
            if c == 0xfff0:
                w0 += 1
                if pend: w += pend; by[f] += pend
                pend = 0; continue
            if c == 0x40 and (f in RD and (small is None or r0 in small) or f == 0x1fb48 and r0 in block):
                B, m = (K, csets) if r0 in const else (C, sets)
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    if B[x % m] != x: B[x % m] = x; pend += 1        # one wait per missing line
                    else: hits += 1
                continue
            if c in (0x20, 0x21):
                pend = 1
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    if C[x % sets] == x: C[x % sets] = 0
                    if K[x % csets] == x: K[x % csets] = 0
            elif c == 0x40: pend = 1
            elif c == 0xb4:
                x = ea >> 7
                if LOCK(pc, r0) and lock: C = [0] * sets
                if C[x % sets] == x: C[x % sets] = 0
        per.append((w0 - s0, w - s))
    return w0, w, by, per
if __name__ == '__main__':
    for s in sys.argv[1:]:
        J = read(s)
        for nm, kw in (('V1 small only', dict(block=(), const=())), ('V2 + block', dict(const=())), ('V3 + constants', {}), ('V3, 128 lines', dict(sets=128)), ('V3, 64 lines', dict(sets=64)), ('V3, const 16', dict(csets=16)), ('V3 const 64', dict(csets=64))):
            a, b, by, per = sim(J, **kw); print(s, '%-16s waits %d -> %d = %.0f %%   by function %s' % (nm, a, b, 100. * b / a, [(hex(k), v) for k, v in by.most_common(8)]))
            if nm.startswith('V3 +'): print('   per job', per)
        # V3 with only the N busiest small sites
        S = collections.Counter(r0 & 0x3ffff for n, h, L in J for c, l, ea, k, pc, r0, r1, cy in L if c == 0x40 and fn(pc) in RD)
        for N in (20, 40, 60, 80, 120, 200): a, b, by, per = sim(J, small={k for k, v in S.most_common(N)}); print('   only the %d busiest small sites (of %d, they make %d of %d reads): %d waits' % (N, len(S), sum(v for k, v in S.most_common(N)), sum(S.values()), b))
