"""ref.py: my own reference, independent of the culling program: what the chip does with the corners (its vertex program, 24 bit numbers), clipping at the near plane, raster, back side.
judge(...) = for a set of triangles: could the chip paint something? 'front' = shows its front side and touches the picture (exact in whole numbers of 1/4096 pixel), 'pixel' = covers at least one sample point"""
import numpy as np
from fractions import Fraction
from spu import tr
def rn(v): return np.asarray(v, np.float64).astype(np.float32).astype(np.float64)
class All:
    """all surfaces with data of a World in one piece"""
    def __init__(s, w):
        s.S = [x for x in w.S if x.on]; s.id = [k for k, x in enumerate(w.S) if x.on]; s.P = np.concatenate([x.P for x in s.S]); s.W = np.concatenate([x.W for x in s.S]); s.n0 = np.cumsum([0] + [x.nv for x in s.S]); s.t0 = np.cumsum([0] + [x.nt for x in s.S]); s.b0 = np.cumsum([0] + [x.nb for x in s.S])
        s.B = np.concatenate([x.B + s.b0[k] for k, x in enumerate(s.S)]); s.sc = np.concatenate([np.full(x.nv, x.scale) for x in s.S]); s.og = np.concatenate([np.tile(x.org, (x.nv, 1)) for x in s.S]); s.T = np.concatenate([x.I + s.n0[k] for k, x in enumerate(s.S)]); s.M = np.concatenate([x.M for x in s.S]); s.ks = np.concatenate([np.full(x.nt, k) for k, x in enumerate(s.S)])
def chip(a, M, C, c379, mode='n'):
    """clip positions of all corners. M = bones (n x 3 x 4 values), C = c372..375, c379 = origin - eye; mode n = every step rounded to nearest, z = cut, f = product and sum in one step to nearest"""
    r = rn if mode in 'nf' else tr; ma = (lambda x, y, z: r(r(x * y) + z)) if mode in 'nz' else (lambda x, y, z: r(x * y + z)); w = r(a.W / 255.0)
    R = r(w[:, 0, None, None] * M[a.B[:, 0]])
    for k in (1, 2, 3): R = ma(w[:, k, None, None], M[a.B[:, k]], R)
    p = ma(a.P, a.sc[:, None], a.og); q = r(p[:, 1, None] * R[:, :, 1]); q = ma(p[:, 0, None], R[:, :, 0], q); q = ma(p[:, 2, None], R[:, :, 2], q); q = r(R[:, :, 3] + q); q = r(q + c379)
    h = r(q[:, 1, None] * C[1]); h = ma(q[:, 0, None], C[0], h); h = ma(q[:, 2, None], C[2], h); return r(h + C[3])
def judge(H, T, near, W=960, HH=720, sub=4096, back=-1, exact=True):
    """H = clip positions, T = triangles. Result: front (bool), pixel (bool), cross product in pixels^2 of the triangles in front of the near plane (nan = cut by it)"""
    n = len(T); front = np.zeros(n, bool); pix = np.zeros(n, bool); cr = np.full(n, np.nan); x, y, w = H[:, 0], H[:, 1], H[:, 3]; tw = w[T]
    allf = (tw >= near).all(1); no = (tw < near).all(1); mix = ~allf & ~no; iw = np.where(w > 0, w, 1.0)
    X = np.rint((x / iw * (W / 2) + W / 2) * sub); Y = np.rint((-y / iw * (HH / 2) + HH / 2) * sub); k = np.nonzero(allf)[0]
    if len(k):
        t = T[k]; x0, y0 = X[t[:, 0]], Y[t[:, 0]]; bx, by, cx, cy = X[t[:, 1]] - x0, Y[t[:, 1]] - y0, X[t[:, 2]] - x0, Y[t[:, 2]] - y0; c = bx * cy - by * cx; big = np.maximum(np.maximum(abs(bx), abs(by)), np.maximum(abs(cx), abs(cy))) > 6e7; cr[k] = c / sub / sub       # exact below 2^53
        for j in np.nonzero(big & (abs(c) < 1e9))[0]: c[j] = float(np.sign(int(bx[j]) * int(cy[j]) - int(by[j]) * int(cx[j])))
        f = c * -back > 0; xs, ys = X[t], Y[t]; ins = (xs.max(1) > 0) & (xs.min(1) < W * sub) & (ys.max(1) > 0) & (ys.min(1) < HH * sub)
        g = np.nonzero(f & ins)[0]
        if not exact: front[k[g]] = True; g = g[:0]
        for j in g:
            P = [(int(xs[j, q]), int(ys[j, q])) for q in range(3)]; a, b = touch(P, W * sub, HH * sub, sub); front[k[j]] = a; pix[k[j]] = b
    # triangles that the near plane cuts: first in one step (all corners behind one edge of the picture, or the sign of the determinant of the clip coordinates = side that shows), the rest one by one
    xx, yy = x[T], y[T]; a0, a1, a2 = xx[:, 0] * (yy[:, 1] * tw[:, 2] - yy[:, 2] * tw[:, 1]), xx[:, 1] * (yy[:, 2] * tw[:, 0] - yy[:, 0] * tw[:, 2]), xx[:, 2] * (yy[:, 0] * tw[:, 1] - yy[:, 1] * tw[:, 0]); det = a0 + a1 + a2; tol = 1e-12 * (abs(a0) + abs(a1) + abs(a2)); e = 1 + 1e-6
    out = (xx > tw + abs(tw) * 1e-6).all(1) | (-xx > tw + abs(tw) * 1e-6).all(1) | (yy > tw + abs(tw) * 1e-6).all(1) | (-yy > tw + abs(tw) * 1e-6).all(1); mix &= ~out & (det * back > -tol)
    for j in np.nonzero(mix)[0]:
        P = clipnear([(H[v, 0], H[v, 1], H[v, 3]) for v in T[j]], near)
        if len(P) < 3: continue
        Q = [(int(round(px / pw * (W / 2) * sub + W / 2 * sub)), int(round(-py / pw * (HH / 2) * sub + HH / 2 * sub))) for px, py, pw in P]
        ar = sum(Q[i][0] * Q[(i + 1) % len(Q)][1] - Q[i][1] * Q[(i + 1) % len(Q)][0] for i in range(len(Q)))
        if ar * -back > 0: a, b = touch(Q, W * sub, HH * sub, sub); front[j] = a; pix[j] = b
    return front, pix, cr
def clipnear(P, near):
    O = []; n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if a[2] >= near: O.append(a)
        if (a[2] >= near) != (b[2] >= near): t = (near - a[2]) / (b[2] - a[2]); O.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), near))
    return O
def touch(P, W, H, sub):
    """polygon with whole numbers: (has a part with an area inside of the picture, covers a sample point: middle of a pixel or one of the usual places of 2 and 4 samples)"""
    Q = [(Fraction(x), Fraction(y)) for x, y in P]
    for ax, lim, s in ((0, 0, 1), (0, W, -1), (1, 0, 1), (1, H, -1)):
        O = []; n = len(Q)
        for i in range(n):
            a, b = Q[i], Q[(i + 1) % n]; da, db = (a[ax] - lim) * s, (b[ax] - lim) * s
            if da >= 0: O.append(a)
            if (da > 0 and db < 0) or (da < 0 and db > 0): t = Fraction(da, da - db); O.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        Q = O
        if len(Q) < 3: return False, False
    ar = sum(Q[i][0] * Q[(i + 1) % len(Q)][1] - Q[i][1] * Q[(i + 1) % len(Q)][0] for i in range(len(Q)))
    if ar == 0: return False, False
    s = 1 if ar > 0 else -1; x0, x1, y0, y1 = [int(f(q[k] for q in Q)) // sub for k, f in ((0, min), (0, max), (1, min), (1, max))]; F = [(float(a), float(b)) for a, b in Q]
    def hits(x0, x1, y0, y1):
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        for ox, oy in ((.5, .5), (.25, .25), (.75, .75), (.375, .125), (.875, .375), (.125, .625), (.625, .875)):
            px, py = (gx + ox) * sub, (gy + oy) * sub; ok = np.ones(px.shape, bool)
            for i in range(len(F)): a, b = F[i], F[(i + 1) % len(F)]; ok &= ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) * s >= 0
            if ok.any(): return True
        return False
    if (x1 - x0 + 1) * (y1 - y0 + 1) > 400:                 # large: first look around the middle
        cx, cy = int(sum(q[0] for q in F) / len(F) / sub), int(sum(q[1] for q in F) / len(F) / sub)
        if hits(max(x0, cx - 5), min(x1, cx + 5), max(y0, cy - 5), min(y1, cy + 5)): return True, True
    return True, hits(x0, x1, y0, y1)
