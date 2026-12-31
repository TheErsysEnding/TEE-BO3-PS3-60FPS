"""what a cache of 128 byte lines for the small reads saves.  Rules: small get (<= 16) through the cache; put: throw out the lines it touches (or keep and update); atomic: throw out everything"""
import sys, collections
from dma import read, fn
def sim(J, ways, sets, small=16, flush='all', big=0, upd=0):
    hit = miss = other = 0; per = []
    for n, h, L in J:
        C = [[] for _ in range(sets)]; m0 = miss + other
        for c, l, ea, k, pc, r0, r1, cy in L:
            a = ea >> 7
            if c == 0x40 and (k <= small or (big and k <= big)):
                b = (ea + k - 1) >> 7
                for x in range(a, b + 1):
                    S = C[x % sets]
                    if x in S: S.remove(x); S.append(x); hit += x == b
                    else:
                        miss += 1; S.append(x)
                        if len(S) > ways: S.pop(0)
                continue
            other += 1
            if c == 0x20 and not upd:
                for x in range(a, ((ea + k - 1) >> 7) + 1):
                    if x in C[x % sets]: C[x % sets].remove(x)
            if c >= 0xb0:
                if flush == 'all' and c != 0xd0: C = [[] for _ in range(sets)]
                elif flush == 'line':
                    if a in C[a % sets]: C[a % sets].remove(a)
        per.append(miss + other - m0)
    return hit, miss, other, per
if __name__ == '__main__':
    for s in sys.argv[1:]:
        J = read(s); tot = sum(len(j[2]) for j in J); print('==', s, tot)
        for fl in ('all', 'line'):
            for ways, sets in ((1, 1), (4, 1), (8, 1), (16, 1), (1, 16), (2, 8), (4, 4), (4, 8), (4, 16), (8, 16)):
                h, m, o, p = sim(J, ways, sets, flush=fl); print('flush %-4s %2d ways %2d sets (%5d bytes): hits %6d misses %6d others %6d = %5.1f %% of the transfers, largest job %d of %d' % (fl, ways, sets, ways * sets * 128, h, m, o, 100. * (m + o) / tot, max(p), max(len(j[2]) for j in J)))
        for b in (64, 128, 256):
            h, m, o, p = sim(J, 4, 8, big=b, flush='all'); print('also reads up to', b, h, m, o, '%.1f %%' % (100. * (m + o) / tot))
