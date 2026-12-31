"""condgain.py: what a limit T for reports/conditions would bring: price of a condition (ns, first argument, default 450) against the vertex work of the hidden draws that are then drawn (simulator, picture without conditions)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
import condstat, condpair
from frame import *
price = float(sys.argv[1]) if len(sys.argv) > 1 else 450
F = '@BO3@/build/wf2/sim/t_nc_draws.txt'; L = [l.split() for l in open(F)]; ix = {n: i for i, n in enumerate(L[0])}; S = {}
for r in L[1:]: S[int(r[ix['step']]), int(r[ix['addr']], 16)] = r
D, C, R, _ = condstat.pairs('frame2'); DK, CK = condpair.kinds('frame2'); X = []; miss = 0; print([c for c in L[0]][:40])
z, rr = load('frame2'); ad = {}
for k in C:
    st, n, ia, a = C[k][0]; c = [(s, q) for (s, q) in S if s == st and 0 <= a - q < 64]
    X.append((k, st, n // 3, R[k] == 0, CK[k][0][2], a))
A = collections.defaultdict(list)
for (s, q) in S: A[s].append(q)
import bisect
for s in A: A[s].sort()
G = []
for k, st, tri, hid, kind, a in X:
    L_ = A[st]; i = bisect.bisect_right(L_, a) - 1; q = L_[i] if i >= 0 else None
    if q is None or a - q > 400: miss += 1; continue
    r = S[st, q]; G.append((st, tri, hid, kind, int(r[ix['idx']]) if 'idx' in ix else 0, float(r[ix['vprun']]), float(r[ix['tri']])))
print('joined', len(G), 'missing', miss, 'same index count', sum(g[4] == 3 * g[1] for g in G))
for kind, steps in (('surface', (17, 18)), ('instance', (16, 19))):
    print(kind, 'draws with a condition', sum(g[3] == kind for g in G)); print('   T   draws <= T  hidden   price of the conditions ms   vertex work of the hidden ones ms   gain ms')
    for T in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 100, 200, 511, 99999):
        g = [x for x in G if x[3] == kind and x[1] <= T]; h = [x for x in g if x[2]]; a = len(g) * price / 1e6; b = sum(x[5] for x in h) / 8 / 500e6 * 1e3; print('%5d %8d %8d   %8.3f %8.3f   %+.3f' % (T, len(g), len(h), a, b, a - b))
