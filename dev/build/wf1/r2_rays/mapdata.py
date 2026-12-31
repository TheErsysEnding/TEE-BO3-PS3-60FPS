"""mapdata.py snap: how the tree of the map lies in memory (nodes, planes, leaves, trees inside the leaves, brushes)"""
import sys, collections, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *; import numpy as np
snap = sys.argv[1] if len(sys.argv) > 1 else 'fire'
m = rig(snap, 'main'); cm = m.r32(0xe138d0); W = [m.r32(cm + 4 * i) for i in range(64)]; print('cm %x' % cm); print(' '.join('%d:%x' % (4 * i, w) for i, w in enumerate(W)))
nn, nodes, nl, leafs = m.r32(cm + 92), m.r32(cm + 96), m.r32(cm + 100), m.r32(cm + 104); print('nodes %d at %x, leaves %d at %x' % (nn, nodes, nl, leafs))
N = np.frombuffer(m.read(nodes, 12 * nn), '>i4').reshape(-1, 3).astype(np.int64); pl = N[:, 0]; lo = pl.min(); print('planes from %x to %x = %d places, multiple of 20: %s, different ones %d' % (lo, pl.max(), (pl.max() - lo) // 20 + 1, ((pl - lo) % 20 == 0).all(), len(set(pl.tolist()))))
i = np.arange(nn); P = (pl - lo) // 20
for c in (1, 2): x = N[:, c]; q = x >= 0; print('child %d: %d nodes, %d leaves, next one in memory %d, distance median %d, within 8: %d' % (c - 1, q.sum(), (~q).sum(), (x[q] == i[q] + 1).sum(), np.median(np.abs(x[q] - i[q])), (np.abs(x[q] - i[q]) < 8).sum()))
print('plane of the next node minus own plane:', collections.Counter(np.diff(P).tolist()).most_common(8)); q = N[:, 2] >= 0; print('plane of child 1 minus own plane:', collections.Counter((P[N[q, 2]] - P[q]).tolist()).most_common(6))
b = np.frombuffer(m.read(int(lo), int(pl.max() - lo) + 20), '>f4').reshape(-1, 5); T = np.frombuffer(m.read(int(lo), int(pl.max() - lo) + 20), 'u1').reshape(-1, 20)[:, 16]
print('types of the planes', collections.Counter(T.tolist())); t = T[P]
for k in range(3): q = P[t == k]; u = np.eye(3)[k]; print('type %d: %d nodes, normal exactly the axis %d' % (k, len(q), (b[q, :3] == u).all(1).sum()))
q = P[t == 3]; print('other planes with a component of exactly 1: %d of %d' % ((np.abs(b[q, :3]) == 1).any(1).sum(), len(q)))
# depth of the tree
D = np.zeros(nn, int); mx = 0; ordn = [(0, 0)]
while ordn:
    k, d = ordn.pop(); D[k] = d; mx = max(mx, d)
    for c in (1, 2):
        if N[k, c] >= 0: ordn.append((int(N[k, c]), d + 1))
print('depth: max %d, median %d' % (mx, np.median(D)))
L = np.frombuffer(m.read(leafs, 48 * nl), '>i4').reshape(-1, 12); print('leaf examples'); [print('   ', L[k].tolist()) for k in (0, 1, 2, 500, 501)]
cd = m.r32(cm + 8) if False else None
m.close()
