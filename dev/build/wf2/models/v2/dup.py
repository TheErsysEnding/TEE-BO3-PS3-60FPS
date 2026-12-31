"""dup.py rec: how many triangles of the light steps (14..19) are drawn with the same indices, corners and matrix in the depth steps (11, 12)? (would a common table of results save SPE time?)"""
from lib import *
rec = sys.argv[1]; m, O = rd.load(rec); L = [d for d in O if isinstance(d, rd.D) and d.step in (11, 12, 14, 15, 16, 17, 18, 19) and d.prim == 5 and d.idx and d.G.get(0x1740) in (0x10845, 0x11042)]
def mat(d): C = np.asarray(d.C).reshape(512, 4); return C[[372, 373, 374, 375, 376, 377, 378, 379, 392]].tobytes()
S = {'depth': {}, 'light': {}}; seen = {}; W = collections.defaultdict(lambda: collections.Counter())
for d in L:
    n = sum(c for f, c in d.R); g = d.G; k1 = (g.get(0x181c, d.idx), tuple(d.R), g[0x1680], g[0x1740]); k2 = mat(d); c = W[d.step]; c['draws'] += 1; c['tri'] += n // 3
    k = (k1, k2, g.get(0x183c), g.get(0x1830), g.get(0x1834))
    if k in seen: c['same draw'] += 1; c['same tri'] += n // 3; c['first %d' % seen[k]] += 1
    elif (k1, k2) in {(a[0], a[1]) for a in ()}: pass
    else: seen[k] = d.step
    # only the same mesh and matrix, whatever the state
for s in sorted(W): print(rec, s, dict(W[s]))
A = collections.defaultdict(set)
for d in L: g = d.G; A[(g.get(0x181c, d.idx), g[0x1680], mat(d))].add((d.step, tuple(d.R)))
o = collections.Counter()
for k, v in A.items(): o[tuple(sorted({s for s, r in v}))] += 1
print(o.most_common(20))
