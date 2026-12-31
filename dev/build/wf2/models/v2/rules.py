"""rules.py rec steps: how many triangles does every rule leave, and what remains for the chip (corners through a queue of 24)?
away = turned away with a margin; out = all corners outside of the same edge; box = no pixel centre in the box; one = box holds one centre (or a 1 x 2, 2 x 1, 2 x 2 group) and the centre lies outside of an edge"""
import sys; from lib import *; sys.path.insert(0, '@BO3@/build/wf2/mem'); from vcache import fifo; import numba as nb
@nb.njit(cache=False)
def cls(X, Y, W, T, vw, vh, cull, m, wmin, out):
    """out: bits 1 away, 2 outside, 4 box empty, 8 no centre in a box of at most 2 x 2, 16 no centre at all (box up to 400 centres), 32 exact: no centre with margin 0 or away"""
    for t in range(T.shape[0]):
        a, b, c = T[t]; r = 0; w0, w1, w2 = W[a], W[b], W[c]
        # outside: compared before the division, one pixel margin
        kx, ky = vw / 2 + 1, vh / 2 + 1; x0, x1, x2, y0, y1, y2 = X[a], X[b], X[c], Y[a], Y[b], Y[c]
        if (x0 > w0 * kx and x1 > w1 * kx and x2 > w2 * kx) or (x0 < -w0 * kx and x1 < -w1 * kx and x2 < -w2 * kx) or (y0 > w0 * ky and y1 > w1 * ky and y2 > w2 * ky) or (y0 < -w0 * ky and y1 < -w1 * ky and y2 < -w2 * ky): r |= 2
        if w0 > wmin and w1 > wmin and w2 > wmin:
            x0 /= w0; x1 /= w1; x2 /= w2; y0 /= w0; y1 /= w1; y2 /= w2
            ux, uy, vx, vy = x1 - x0, y1 - y0, x2 - x0, y2 - y0; d = ux * vy - uy * vx
            if cull and d + m * (abs(ux) + abs(uy) + abs(vx) + abs(vy)) + .02 * (m > 0) <= 0: r |= 1
            lx, hx, ly, hy = min(x0, x1, x2) - m - .5, max(x0, x1, x2) + m - .5, min(y0, y1, y2) - m - .5, max(y0, y1, y2) + m - .5
            i0, i1, j0, j1 = int(np.ceil(lx)), int(np.floor(hx)), int(np.ceil(ly)), int(np.floor(hy))
            if i1 < i0 or j1 < j0: r |= 4 | 8 | 16
            elif (i1 - i0 + 1) * (j1 - j0 + 1) <= 400:
                s = 1. if d > 0 else -1.; hit = False
                e = ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0))
                for j in range(j0, j1 + 1):
                    for i in range(i0, i1 + 1):
                        ok = True
                        for (p, q, u, v) in e:
                            f = ((u - p) * (j + .5 - q) - (v - q) * (i + .5 - p)) * s
                            if f < -m * (abs(u - p) + abs(v - q)): ok = False
                        if ok: hit = True
                if not hit:
                    r |= 16
                    if i1 - i0 <= 1 and j1 - j0 <= 1: r |= 8
        out[t] = r
def pos(d, u):
    """window position times w (from the middle of the picture), w; None when something is missing"""
    W = sm.world(d, u)
    if W is None: return None
    P = sm.clip(d, W).astype(np.float64); g = d.G; return P[:, 0] * sm.f32(g[0xa30]), P[:, 1] * sm.f32(g[0xa34]), P[:, 3]
if __name__ == '__main__':
    rec = sys.argv[1]; ST = [int(x) for x in sys.argv[2:]]; m = sm.M(rec); S = {}
    for d in sm.draws(m, tuple(ST)):
        if isinstance(d, tuple) or d.prim != 5: continue
        I = sm.indices(d)
        if I is None: continue
        u, inv = np.unique(I, return_inverse=True); p = pos(d, u)
        if p is None: continue
        T = inv.reshape(-1, 3).astype(np.int64); g = d.G; o = S.setdefault(d.step, [0, 0, fifo_ := 0, {}]); o[0] += 1; o[1] += len(T); o[2] += fifo(inv.astype(np.int64).reshape(-1), 24)
        for mg in (0., .05, .1, .15):
            r = np.zeros(len(T), np.int64); cls(p[0], p[1], p[2], T, float(g[0x8c0] >> 16), float(g[0x8c4] >> 16), 1 if g.get(0x183c) else 0, mg, 1e-4 if mg == 0 else 4., r)
            for nm, bits in (('away+out', 3), ('+box', 7), ('+2x2', 15), ('+all', 31)):
                k = T[(r & bits) == 0].reshape(-1); q = o[3].setdefault((mg, nm), [0, 0, 0]); q[0] += len(k) // 3; q[1] += fifo(k, 24) if len(k) else 0; q[2] += len(k) == 0
    for s in sorted(S):
        o = S[s]; print('%s step %d: %d draws, %d triangles, %d transforms' % (rec, s, o[0], o[1], o[2]))
        for k, q in o[3].items(): print('   margin %.2f %-9s left %6d triangles %6d transforms, %4d draws empty' % (*k, *q))
