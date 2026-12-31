"""condstat.py rec [threshold ..]: reports of the depth step against the conditions of the lit steps: same number of indices? how many are hidden, by size of the draw"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def pairs(rec):
    m = Mem(rec); H = starts(m); base, slot = m.h[14], m.h[15]; st = 0; D = {}; C = {}; cur = None; n = 0; fi = None; ia = 0; pend = None; every = []
    for a, me, V in walk(m, H[0]):
        if isinstance(me, str): break
        k = me & 0x1ffff
        if k == 0x1800:
            q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
            if 0 <= q < 96:
                if q % 2 == 0: st = q // 2
                continue
            if st == 12 and pend: D[(V[0] & 0xffffff) >> 4] = pend; pend = None
        elif k == 0x1e98: cur = (V[0] & 0xffffff) >> 4 if V[0] >> 24 == 2 else None
        elif k == 0x181c: ia = V[0]
        elif k in (0x11824, 0x1824): n += sum((v >> 24) + 1 for v in V); fi = V[0] & 0xffffff if fi is None else fi
        elif k == 0x1808:
            if V[0]: n = 0; fi = None
            else:
                pend = (n, ia + 2 * (fi or 0)); every.append((st, n))
                if cur is not None: C.setdefault(cur, []).append((st, n, ia + 2 * (fi or 0), a))
    R = {k: struct.unpack('>4I', m.b(0x39d00000 + 16 * k, 16))[2] for k in D}
    return D, C, R, every
if __name__ == '__main__':
    for rec in sys.argv[1:2] or ['frame2']:
        D, C, R, E = pairs(rec); same = sum(1 for k in C if k in D and all(c[1] == D[k][0] for c in C[k])); sameaddr = sum(1 for k in C if k in D and all(c[1:3] == D[k] for c in C[k]))
        print(rec, 'reports', len(D), 'conditions', sum(map(len, C.values())), 'numbers', len(C), 'same number of indices', same, 'and same place of the indices', sameaddr); diff = [(k, D.get(k), C[k]) for k in C if k not in D or any(c[1] != D[k][0] for c in C[k])]; print('  different:', diff[:5])
        print('  indices of the draw    draws  hidden (report 0)  indices hidden'); T = [6, 12, 18, 24, 30, 48, 72, 96, 150, 300, 600, 1200, 3000, 99999]; lo = 0
        for t in T:
            q = [k for k in C if lo < D[k][0] <= t]; h = [k for k in q if R[k] == 0]; print('  %6d .. %6d        %5d  %5d              %7d of %7d' % (lo + 1, t, len(q), len(h), sum(D[k][0] for k in h), sum(D[k][0] for k in q))); lo = t
