"""counts WAITS (round trips) with a direct mapped / n way cache of 128 byte lines.
rules: small get (<= small) through the cache; block gets <= big through the cache when all their lines ... (each missing line = one transfer, one wait for all); put: updates or invalidates; lock taken (atomic at the lock table): everything out"""
import sys, collections
from dma import read, fn
LOCK = lambda pc, r0: fn(pc) == 0x20ba8
def sim(J, ways, sets, small=16, big=0, upd=0, atom='lock', keepf=None):
    w = 0; w0 = 0; per = []; mis = 0; hit = 0; byc = collections.Counter()
    for n, h, L in J:
        C = [[] for _ in range(sets)]; s = w; pend = 0; dirty = 0
        def look(a, k):
            nonlocal mis, hit
            m = 0
            for x in range(a >> 7, ((a + k - 1) >> 7) + 1):
                S = C[x % sets]
                if x in S: S.remove(x); S.append(x)
                else:
                    m = 1; mis += 1; S.append(x)
                    if len(S) > ways: S.pop(0)
            hit += not m; return m
        for c, l, ea, k, pc, r0, r1, cy in L:
            if c == 0xfff0:
                w0 += 1
                if pend: w += 1; byc[fn(pc)] += 1
                pend = 0; continue
            if c == 0x40 and (k <= small and fn(pc) in (0x1f518, 0x1f5a0, 0x1f640, 0x1f6d8, 0x1f770) or k <= big):
                if look(ea, k): pend = 1
                continue
            if c == 0x20:
                pend = 1
                if not upd:
                    for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                        S = C[x % sets]
                        if x in S: S.remove(x)
            elif c == 0x40: pend = 1
            elif c == 0xb4:
                if atom == 'all' or LOCK(pc, r0):
                    if keepf is None: C = [[] for _ in range(sets)]
                    else: C = [[x for x in S if keepf(x << 7)] for S in C]
                else:
                    x = ea >> 7; S = C[x % sets]
                    if x in S: S.remove(x)
        per.append(w - s)
    return w0, w, mis, hit, per, byc
if __name__ == '__main__':
    for s in sys.argv[1:]:
        J = read(s); print('==', s)
        for kw in (dict(atom='all'), dict(), dict(upd=1), dict(big=128), dict(big=256), dict(big=256, upd=1), dict(keepf=lambda a: 1), dict(keepf=lambda a: 1, upd=1, big=256)):
            for ways, sets in ((1, 64), (1, 128), (1, 256), (2, 64), (4, 64)):
                a, w, m, h, p, b = sim(J, ways, sets, **kw); print('%-46s %d x %3d: waits %d -> %d (%.0f %%), line misses %d, largest job %d' % (str({k: (v if not callable(v) else 'never flushed') for k, v in kw.items()}), ways, sets, a, w, 100. * w / a, m, max(p)))
        print('left', [(hex(k), v) for k, v in b.most_common(12)])
