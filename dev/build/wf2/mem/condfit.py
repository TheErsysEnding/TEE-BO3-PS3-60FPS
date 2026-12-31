"""condfit.py: price of a condition, of a hidden draw and of a report out of the measurement steps_grenze.txt (rule T = 4, 12, 24, 64, 511) and the draw list of frame2; then the best limit T"""
import sys, collections, bisect; sys.path.insert(0, '@BO3@/build/wf2/mem')
import condstat, condpair
from frame import *
D, C, R, E = condstat.pairs('frame2'); DK, CK = condpair.kinds('frame2')
TS = (4, 12, 24, 64, 511); M12 = (-.158, -.234, -.247, -.249, -.253); M17 = (.009, .017, .016, .027, .039); M18 = (-.058, .041, .056, .082, .099)
S = [(C[k][0][0], C[k][0][1] // 3, R[k] == 0) for k in C if CK[k][0][2] == 'surface' or CK[k][0][2] == 'FA']
print('kinds', collections.Counter(CK[k][0][2] for k in C), 'reports', len(D), 'conditions of surfaces', len(S))
rep = [D[k][0] // 3 for k in D]; dk = collections.Counter(str(DK[k])[:40] for k in list(DK)[:3]) if isinstance(DK, dict) else None; print(dk)
for T, m in zip(TS, M12): n = sum(t <= T for t in rep); print('T %4d reports left out %5d  measured %.3f ms  = %.0f ns each' % (T, n, m, -m / n * 1e6))
def row(st, T): g = [x for x in S if x[0] == st and x[1] <= T]; h = [x for x in g if x[2]]; return len(g), len(h), sum(x[1] for x in h)
A = []; b = []
for st, M in ((17, M17), (18, M18)):
    for T, m in zip(TS, M):
        n, h, t = row(st, T); print('step %d T %4d conditions %5d hidden %5d triangles hidden %6d measured %+.3f' % (st, T, n, h, t, m))
        if st == 18: A.append((-n, h, t)); b.append(m)
A = np.array(A, float); b = np.array(b); x, res, rk, sv = np.linalg.lstsq(A, b, rcond=None); print('fit step 18: condition %.0f ns, hidden draw %.0f ns + %.1f ns per triangle, rest' % tuple(x * 1e6), (A @ x - b).round(4))
import itertools
best = None
for a in range(0, 700, 20):
    for h in range(0, 900, 20):
        # least squares in the price per triangle with a, h fixed, all prices >= 0
        q = b + a / 1e6 * -A[:, 0] - h / 1e6 * A[:, 1]; c = max(0, (q @ A[:, 2]) / (A[:, 2] @ A[:, 2])); e = ((A[:, 2] * c - q) ** 2).sum()
        if best is None or e < best[0]: best = (e, a, h, c * 1e6)
print('fit with prices >= 0: error %.4f condition %d ns, hidden draw %d ns + %.1f ns per triangle' % (best[0] ** .5, *best[1:]))
e, a, h, c = best
print('  T  steps 17+18 ms (model)   by step 18 only')
for T in (1, 2, 3, 4, 5, 6, 8, 10, 12):
    o = []
    for st in (17, 18): n, hh, t = row(st, T); o.append((-a * n + h * hh + c * t) / 1e6)
    print('%4d  %+.3f  %+.3f   conditions left out %d hidden %d reports left out %d' % (T, sum(o), o[1], row(17, T)[0] + row(18, T)[0], row(17, T)[1] + row(18, T)[1], sum(t <= T for t in rep)))
