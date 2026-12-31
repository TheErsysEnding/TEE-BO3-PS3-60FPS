"""condpair.py rec..: which function of the jobs wrote the draw with the report and the draw with the condition (seen from the commands around it); is it always the same kind on both sides?"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def kinds(rec):
    m = Mem(rec); H = starts(m); base, slot = m.h[14], m.h[15]; st = 0; D = {}; C = {}; seq = []; n = 0; cur = None
    for a, me, V in walk(m, H[0]):
        if isinstance(me, str): break
        k = me & 0xffff
        if k == 0x1800:
            q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
            if 0 <= q < 96:
                if q % 2 == 0: st = q // 2; seq = []
                continue
            if st == 12 and last: D[(V[0] & 0xffffff) >> 4] = last
            continue
        if k == 0x1e98: cur = (V[0] & 0xffffff) >> 4 if V[0] >> 24 == 2 else None; continue
        if k == 0x1824: n += sum((v >> 24) + 1 for v in V)
        if k == 0x1808 and V[0] == 0:
            kind = 'instance' if any(x[0] == 0x1efc and x[1] in (17, 33) for x in seq[-2:]) else 'surface'
            last = (st, n, kind, tuple('%x:%d' % s[:2] for s in seq[-3:]))
            if cur is not None: C.setdefault(cur, []).append(last)
            seq = []; n = 0; continue
        if k in (0x1714, 0x181c, 0x1808, 0x1824): continue
        seq.append((k, len(V), V[0]))
    return D, C
if __name__ == '__main__':
    for rec in sys.argv[1:] or ['frame2']:
        D, C = kinds(rec); T = collections.Counter()
        for k in C:
            for c in C[k]: T[D[k][2], c[0], c[2], c[1] == D[k][1]] += 1
        print(rec); [print('  depth: %-22s lit step %2d: %-22s same number of indices %s: %d' % (*k, v)) for k, v in sorted(T.items())]
