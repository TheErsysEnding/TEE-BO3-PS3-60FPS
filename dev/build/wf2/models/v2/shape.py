"""shape.py rec step: what follows what in a list: sizes of the draws, same corners / same matrix as the draw before, commands between two draws"""
from lists import *; rec, st = sys.argv[1], int(sys.argv[2]); D_ = [d for d in sm.draws(sm.M(rec), (st,)) if not isinstance(d, tuple) and d.prim == 5]
n = np.array([sum(c for f, c in d.R) for d in D_]); print(len(n), 'draws', n.sum() // 3, 'triangles'); H = np.histogram(n // 3, [0, 1, 2, 3, 4, 5, 9, 13, 17, 33, 65, 129, 257, 513, 1025, 9999]); T = np.histogram(n // 3, H[1], weights=n // 3)[0]; print('triangles per draw: ', [(int(a), int(b), int(c)) for a, b, c in zip(H[1], H[0], T)])
same = collections.Counter(); prev = None; load = 0; own = 0; rng = []; uni = 0
top = low = None
for d in D_:
    I = sm.indices(d); 
    if I is None: continue
    k = (d.G.get(0x1680), d.G.get(0x1740), d.C[376:380].tobytes(), d.C[392].tobytes()); lo, hi = int(I.min()), int(I.max()); own += hi - lo + 1; rng.append(hi - lo + 1); uni += len(np.unique(I))
    if prev is not None: same['corners'] += k[:2] == prev[:2]; same['matrix'] += k[2:] == prev[2:]; same['both'] += k == prev
    if prev == k and lo >= low and hi - low < 2000: load += max(0, hi + 1 - top); top = max(top, hi + 1)
    else: load += hi - lo + 1; low, top = lo, hi + 1
    prev = k
print(dict(same), 'corners: used %d, own ranges %d, window kept over the draws %d' % (uni, own, load)); print('range per draw', np.percentile(rng, [10, 25, 50, 75, 90, 99]).tolist(), 'index addresses follow each other:', sum(1 for a, b in zip(D_, D_[1:]) if a.G[0x181c] + 2 * sum(c for f, c in a.R) == b.G[0x181c]))
m, R, g = lists(rec); L = max(R, key=lambda L: L['steps'].get(st, 0)); K = collections.Counter(); Z = 0
for s, b in L['spans']:
    W = m.arr(s, b // 4, '>u4'); i = 0
    while i < len(W):
        w = int(W[i])
        if w == 0: Z += 1; i += 1; continue
        if w & 3 == 2: K['call'] += 1; i += 1; continue
        c = w >> 18 & 0x7ff; me = w & 0x1ffc; K['%x n%d%s' % (me, c, ' c%d' % W[i + 1] if me == 0x1efc else '')] += 1; i += 1 + c
print('zero words', Z, K.most_common(30))
