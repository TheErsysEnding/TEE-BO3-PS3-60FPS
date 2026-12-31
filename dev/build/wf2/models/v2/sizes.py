"""sizes.py rec steps: how much the draws of every size contribute (way C of pieces.py)"""
import sys; from lib import *; sys.path.insert(0, '@BO3@/build/wf2/mem'); from vcache import fifo
from rules2 import posd; from pieces import pc
rec = sys.argv[1]; m = sm.M(rec); S = {}; F = collections.Counter(); B = [6, 12, 24, 36, 72, 144, 288, 768, 3000, 99999]
for d in sm.draws(m, tuple(int(x) for x in sys.argv[2:])):
    if isinstance(d, tuple) or d.prim != 5: continue
    I = sm.indices(d)
    if I is None: continue
    n = int(I.max()) + 1; p = posd(d, np.arange(n))
    if p is None: continue
    g = d.G; I = I.astype(np.int64); r = np.zeros(len(I) // 3, np.int64); st = np.zeros(5, np.int64)
    pc(p[0], p[1], p[2], p[3] * 2. ** -20, I, 1023, float(g[0x8c0] >> 16), float(g[0x8c4] >> 16), 1 if g.get(0x183c) else 0, 1 / 64, 760., 1., r, st)
    z = I.reshape(-1, 3)[(r >> 2 & 1) == 1].reshape(-1); b = next(x for x in B if len(I) <= x); o = S.setdefault((d.step, b), [0] * 7)
    o[0] += 1; o[1] += len(I) // 3; o[2] += len(z) // 3; o[3] += fifo(I.reshape(-1), 24); o[4] += fifo(z, 24) if len(z) else 0; o[5] += len(z) == 0; o[6] += n
    F[(d.step, '%x' % g.get(0x1740, 0), 'pos&31=%d' % (d.G[0x1680] & 31))] += 1
for k in sorted(S): o = S[k]; print('step %d, up to %5d indices: %5d draws (%4d become empty), triangles %6d -> %6d, transforms %6d -> %6d, corners %6d' % (*k, o[0], o[5], *o[1:5], o[6]))
print(sorted(F.items(), key=lambda x: (x[0][0], -x[1]))[:40])
