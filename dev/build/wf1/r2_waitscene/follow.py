"""follow.py snap: does a figure job read words (through the lines) that belong to a figure whose skeleton order is already written?  (the skeleton jobs run at the same time)"""
import sys, pickle, collections, bisect
from dma import read, fn
from patch_sites import SITES
from pol2 import PL
s = sys.argv[1]; J = read(s); O = pickle.load(open('orders_%s.bin' % s, 'rb'))
Y = sorted({v[29] if len(v) == 35 else v[3] for v in O.values()}); X = {v[28] if len(v) == 35 else v[2] for v in O.values()}
print('orders', len(O), 'scene entries', len(X), 'blocks', len(Y), '%x..%x' % (Y[0], Y[-1]))
when = {}
for j, (n, h, L) in enumerate(J):
    for i, (c, l, ea, k, pc, r0, r1, cy) in enumerate(L):
        if c in (0x20, 0x21):
            for (d, p) in O:
                if ea <= p < ea + k: when.setdefault((d, p), (j, i, '%x' % (r0 & 0x3ffff)))
print('orders whose write is in the log', len(when), collections.Counter(v[2] for v in when.values()))
# owner of every address: (kind, order)
def owner(a):
    if 0x22d9000 <= a < 0x2320000:
        b = 0x22d9fa0 + (a - 0x22d9fa0) // 160 * 160
        return ('scene', b) if b in X else None
    q = bisect.bisect_right(Y, a) - 1
    if q >= 0 and a - Y[q] < 0x4000: return ('block', Y[q])
    return None
own = {}
for k, v in O.items():
    own.setdefault(('scene', v[28] if len(v) == 35 else v[2]), []).append(k); own.setdefault(('block', v[29] if len(v) == 35 else v[3]), []).append(k)
cnt = collections.Counter(); ex = {}; other = collections.Counter(); oex = {}
for j, (n, h, L) in enumerate(J):
    for i, (c, l, ea, k, pc, r0, r1, cy) in enumerate(L):
        r0 &= 0x3ffff
        if c == 0x40 and r0 in SITES and r0 not in PL:
            o = owner(ea)
            if not o: continue
            for q in own[o]:
                if q not in when: continue
                wj, wi, w0 = when[q]
                if wj == j and i > wi: cnt[(o[0], '%x' % r0, '%x' % fn(r0), hex(ea - o[1]))] += 1; ex[(o[0], '%x' % r0)] = (j, i, wi)
                if wj != j: other[(o[0], '%x' % r0, hex(ea - o[1]))] += 1; oex[(o[0], '%x' % r0)] = (j, i, wj, wi, '%x' % ea)
print('reads of the own figure AFTER its order is written:', cnt.most_common(40)); print(list(ex.items())[:6])
print('reads of figures ordered by another job:', other.most_common(20)); print(list(oex.items())[:6])
