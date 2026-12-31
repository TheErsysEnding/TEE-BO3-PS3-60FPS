"""repuse.py rec: which report numbers are written (0x1800) and read by conditions (0x1e98), per step; also every 0x1a8 / 0x17c8 / 0x17cc"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1] if len(sys.argv) > 1 else 'frame2'; m = Mem(rec); H = starts(m); base, slot = m.h[14], m.h[15]; st = 0
W = collections.defaultdict(list); C = collections.defaultdict(list); O = collections.defaultdict(collections.Counter); lastw = {}
rng = []; cur = 0; order = 0
for a, me, V in walk(m, H[0]):
    if isinstance(me, str): break
    k = me & 0x1ffff; order += 1
    if k == 0x1800:
        n = (V[0] & 0xffffff) >> 4; q = n - base - slot * 96
        if 0 <= q < 96:
            if q % 2 == 0: st = q // 2
            continue
        W[st].append((n, V[0] >> 24, a)); lastw[n] = (order, st)
    elif k == 0x1e98:
        if V[0] >> 24 == 2: n = (V[0] & 0xffffff) >> 4; C[st].append((n, a, lastw.get(n)))
        else: O[st]['always'] += 1
    elif k in (0x1a8, 0x17c8, 0x17cc, 0x60, 0x64, 0x68, 0x6c, 0x110): O[st]['%x=%s' % (k, ','.join('%x' % v for v in V[:2]) if k in (0x1a8, 0x17cc) else '')] += 1
print(rec, 'base', base, 'slot', slot)
for s in sorted(set(W) | set(C) | set(O)):
    w = [x[0] for x in W[s]]; c = [x[0] for x in C[s]]
    print('step %2d' % s, 'written %4d' % len(w), '(%d..%d, %d different, types %s)' % (min(w), max(w), len(set(w)), dict(collections.Counter(x[1] for x in W[s]))) if w else '', '| conditions %4d' % len(c), '(%d..%d, %d different; written in step %s)' % (min(c), max(c), len(set(c)), dict(collections.Counter(x[2][1] if x[2] else None for x in C[s]))) if c else '', '|', dict(O[s]))
