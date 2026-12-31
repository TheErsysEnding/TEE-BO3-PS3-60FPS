"""rules2.py rec steps: like rules.py, but with a tolerance per corner: m0 + eps * (|px|+|py|+|pz|+T) * (L + |x| + |y|) / w; T = largest shift of the matrix, L = 565 * 1.2
prints triangles / transforms left for several m0 and eps and the size of the tolerances"""
import sys; from lib import *; sys.path.insert(0, '@BO3@/build/wf2/mem'); from vcache import fifo; import numba as nb
@nb.njit(cache=False)
def cls2(X, Y, W, D, T, vw, vh, cull, m0, wmin, out):
    """D = absolute error of a corner in clip units (already times the scale L); out bits 1 away, 2 outside, 4 box, 8 box of 2 x 2 without a centre"""
    for t in range(T.shape[0]):
        a, b, c = T[t]; r = 0; w0, w1, w2 = W[a], W[b], W[c]; kx, ky = vw / 2 + 1, vh / 2 + 1; x0, x1, x2, y0, y1, y2 = X[a], X[b], X[c], Y[a], Y[b], Y[c]
        if (x0 > w0 * kx and x1 > w1 * kx and x2 > w2 * kx) or (x0 < -w0 * kx and x1 < -w1 * kx and x2 < -w2 * kx) or (y0 > w0 * ky and y1 > w1 * ky and y2 > w2 * ky) or (y0 < -w0 * ky and y1 < -w1 * ky and y2 < -w2 * ky): r |= 2
        if w0 > wmin and w1 > wmin and w2 > wmin:
            x0 /= w0; x1 /= w1; x2 /= w2; y0 /= w0; y1 /= w1; y2 /= w2
            m = m0 + max(D[a] * (678 + abs(x0) + abs(y0)) / w0, D[b] * (678 + abs(x1) + abs(y1)) / w1, D[c] * (678 + abs(x2) + abs(y2)) / w2)
            ux, uy, vx, vy = x1 - x0, y1 - y0, x2 - x0, y2 - y0; d = ux * vy - uy * vx
            if cull and d + 2 * m * (abs(ux) + abs(uy) + abs(vx) + abs(vy)) + 8 * m * m <= 0: r |= 1
            lx, hx, ly, hy = min(x0, x1, x2) - m - .5, max(x0, x1, x2) + m - .5, min(y0, y1, y2) - m - .5, max(y0, y1, y2) + m - .5
            i0, i1, j0, j1 = int(np.ceil(lx)), int(np.floor(hx)), int(np.ceil(ly)), int(np.floor(hy))
            if i1 < i0 or j1 < j0: r |= 4 | 8
            elif i1 - i0 <= 1 and j1 - j0 <= 1:
                s = 1. if d > 0 else -1.; hit = False; e = ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0))
                for j in range(j0, j1 + 1):
                    for i in range(i0, i1 + 1):
                        ok = True
                        for (p, q, u, v) in e:
                            f = ((u - p) * (j + .5 - q) - (v - q) * (i + .5 - p)) * s
                            if f < -2 * m * (abs(u - p) + abs(v - q)) - 4 * m * m: ok = False
                        if ok: hit = True
                if not hit: r |= 8
        out[t] = r
def posd(d, u):
    v = sm.attr(d, 0, u)
    if v is None: return None
    C = cf(d); p = v[:, :3].astype(np.float64) * C[392, 3] + C[392, :3]; W = p @ C[376:379, :3] + C[379, :3]; P = W @ C[372:375] + C[375]; g = d.G
    return P[:, 0] * sm.f32(g[0xa30]), P[:, 1] * sm.f32(g[0xa34]), P[:, 3], np.abs(p).sum(1) + np.abs(C[379, :3]).max() + np.abs(C[392, :3]).max()
if __name__ == '__main__':
    rec = sys.argv[1]; ST = [int(x) for x in sys.argv[2:]]; m = sm.M(rec); S = {}
    for d in sm.draws(m, tuple(ST)):
        if isinstance(d, tuple) or d.prim != 5: continue
        I = sm.indices(d)
        if I is None: continue
        u, inv = np.unique(I, return_inverse=True); p = posd(d, u)
        if p is None: continue
        T = inv.reshape(-1, 3).astype(np.int64); g = d.G; o = S.setdefault(d.step, [0, 0, 0, {}]); o[0] += 1; o[1] += len(T); o[2] += fifo(inv.astype(np.int64).reshape(-1), 24)
        for m0, ep in ((0, 0), (1 / 256, 2 ** -20), (1 / 64, 2 ** -20), (1 / 32, 2 ** -20), (1 / 64, 2 ** -18), (1 / 32, 2 ** -18), (1 / 16, 2 ** -20)):
            r = np.zeros(len(T), np.int64); cls2(p[0], p[1], p[2], p[3] * ep, T, float(g[0x8c0] >> 16), float(g[0x8c4] >> 16), 1 if g.get(0x183c) else 0, m0, 4., r)
            for nm, bits in (('away+out', 3), ('+box', 7), ('+2x2', 15)):
                k = T[(r & bits) == 0].reshape(-1); q = o[3].setdefault((m0, ep, nm), [0, 0, 0]); q[0] += len(k) // 3; q[1] += fifo(k, 24) if len(k) else 0; q[2] += len(k) == 0
    for s in sorted(S):
        o = S[s]; print('%s step %d: %d draws, %d triangles, %d transforms' % (rec, s, o[0], o[1], o[2]))
        for k, q in o[3].items(): print('   m0 %.4f eps %.1e %-9s left %6d triangles %6d transforms, %4d draws empty' % (*k, *q))
