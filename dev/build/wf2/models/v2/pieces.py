"""pieces.py rec steps: what is left when the draws are cut into pieces of N indices:
 A = tolerance per corner, stored as whole number of 1/4096 pixel, OR of the three (the plan for the general way), codes for 'outside' in front of the division
 B = one tolerance per piece (largest of its corners), 'outside' from the box; a piece with a corner w <= wmin stays as it is
 C = B, but the pieces with a corner w <= wmin take the way A"""
import sys; from lib import *; sys.path.insert(0, '@BO3@/build/wf2/mem'); from vcache import fifo; import numba as nb
from rules2 import posd
@nb.njit(cache=False)
def pc(X, Y, W, D, I, N, vw, vh, cull, m0, K0, tmax, out, st):
    """X, Y = clip position * viewport scale (from the middle), D = absolute error of a corner; out: bit 0 A keeps, 1 B keeps, 2 C keeps"""
    nt = len(I) // 3; kx, ky = vw / 2 + 1, vh / 2 + 1
    for s in range(0, len(I), N):
        e = min(len(I), s + N); lo, hi = 1 << 30, -1
        for q in range(s, e): lo = min(lo, I[q]); hi = max(hi, I[q])
        tp = 0.; bad = False
        for v in range(lo, hi + 1):
            if W[v] <= 0: bad = True; break
            x, y = X[v] / W[v], Y[v] / W[v]; t = D[v] * (K0 + abs(x) + abs(y)) / W[v]; tp = max(tp, t)
        if tp > tmax: bad = True
        st[0] += (e - s) // 3; st[2] += hi - lo + 1; st[3] += 1
        if bad: st[1] += (e - s) // 3; st[4] += hi - lo + 1
        for t in range(s // 3, e // 3):
            a, b, c = I[3 * t], I[3 * t + 1], I[3 * t + 2]; w0, w1, w2 = W[a], W[b], W[c]; x0, x1, x2, y0, y1, y2 = X[a], X[b], X[c], Y[a], Y[b], Y[c]; keepA = True
            if (x0 > w0 * kx and x1 > w1 * kx and x2 > w2 * kx) or (x0 < -w0 * kx and x1 < -w1 * kx and x2 < -w2 * kx) or (y0 > w0 * ky and y1 > w1 * ky and y2 > w2 * ky) or (y0 < -w0 * ky and y1 < -w1 * ky and y2 < -w2 * ky): keepA = False
            keepB = True
            if w0 > 0 and w1 > 0 and w2 > 0:
                x0 /= w0; x1 /= w1; x2 /= w2; y0 /= w0; y1 /= w1; y2 /= w2; lx, hx, ly, hy = min(x0, x1, x2) - .5, max(x0, x1, x2) - .5, min(y0, y1, y2) - .5, max(y0, y1, y2) - .5; d = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
                t0 = int(4096 * (m0 + D[a] * (K0 + abs(x0) + abs(y0)) / w0)) + 1; t1 = int(4096 * (m0 + D[b] * (K0 + abs(x1) + abs(y1)) / w1)) + 1; t2 = int(4096 * (m0 + D[c] * (K0 + abs(x2) + abs(y2)) / w2)) + 1
                for way in range(2):
                    m = (t0 | t1 | t2) / 4096 if way == 0 else m0 + tp
                    r = (cull and d + 4 * m * (hx - lx + hy - ly) + 8 * m * m <= 0) or np.floor(hx + m) < np.ceil(lx - m) or np.floor(hy + m) < np.ceil(ly - m)
                    if way == 1 and (lx - m > vw / 2 or hx + m < -vw / 2 or ly - m > vh / 2 or hy + m < -vh / 2): r = True
                    if r and way == 0: keepA = False
                    if r and way == 1: keepB = False
            if bad: keepB = True
            out[t] = keepA | keepB << 1 | (keepA if bad else keepB) << 2
if __name__ == '__main__':
    rec = sys.argv[1]; ST = [int(x) for x in sys.argv[2:]]; m = sm.M(rec); S = {}
    for d in sm.draws(m, tuple(ST)):
        if isinstance(d, tuple) or d.prim != 5: continue
        I = sm.indices(d)
        if I is None: continue
        n = int(I.max()) + 1; p = posd(d, np.arange(n))
        if p is None: continue
        g = d.G; o = S.setdefault(d.step, {}); I = I.astype(np.int64)
        K0 = 760. if d.step in (12, 16, 17, 18, 19) else 1500.
        for N in (384, 1023):
            for tm in (.125, 1., 8.):
                q = o.setdefault((N, tm), [np.zeros(5, np.int64), [0, 0, 0], [0, 0, 0]]); r = np.zeros(len(I) // 3, np.int64)
                pc(p[0], p[1], p[2], p[3] * 2. ** -20, I, N, float(g[0x8c0] >> 16), float(g[0x8c4] >> 16), 1 if g.get(0x183c) else 0, 1 / 64, K0, tm, r, q[0])
                for k in range(3):
                    z = I.reshape(-1, 3)[(r >> k & 1) == 1].reshape(-1); q[1][k] += len(z) // 3; q[2][k] += fifo(z, 24) if len(z) else 0
    for s in sorted(S):
        for k, (st, a, b) in S[s].items(): print('%s step %d pieces of %4d, largest tolerance %.3f: %d triangles in %d pieces, %d corners; in pieces with a near corner %d triangles, %d corners | left A %d / %d  B %d / %d  C %d / %d (triangles / transforms)' % (rec, s, *k, st[0], st[3], st[2], st[1], st[4], a[0], b[0], a[1], b[1], a[2], b[2]))
