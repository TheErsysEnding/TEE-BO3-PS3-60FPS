"""uncut2.py rec: what a box would bring for the sprites that are not parallel to the picture: per picture the share of the cell that is not empty (alpha; and for ONE, ONE / SRC_ALPHA, ONE: colour), box over it"""
import sys; REC = sys.argv[1]; sys.argv = ['trim3.py', REC]
from trim3 import *
from cells import dxt, level
import collections
m, D = draws(REC); FX, FY = 565.0, 754.0; TX = {}; PIC = {}
def clip(P):
    for ax, lim, sg in ((0, 0, 1), (0, 960, -1), (1, 0, 1), (1, 720, -1)):
        Q = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; da, db = sg * (a[ax] - lim), sg * (b[ax] - lim)
            if da >= 0: Q.append(a)
            if (da < 0) != (db < 0): t = da / (da - db); Q.append(a + t * (b - a))
        P = Q
        if len(P) < 3: return 0.0
    P = np.array(P); x, y = P[:, 0], P[:, 1]; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
for d in D:
    G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0)
    if f0 & 0xffff != 0x2842 or o0 >> 31 or len(d['I']) % 6: continue
    t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f
    if fm not in (0x86, 0x88): continue
    C = d['C']; cam = vec(C, 411)[:3]; VP = np.array([vec(C, i) for i in (372, 373, 374, 375)]); I = d['I']
    for k in range(0, len(I), 6):
        raw = m.b(0xc0000000 + o0 + 40 * I[k], 160)
        if raw is None: continue
        P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); H = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H[1]; cw, ch = H[2][0] - u0, H[0][1] - v0
        if cw <= 0 or ch <= 0 or cw > 1.01 or ch > 1.01: continue
        F3 = VP[:3, 3]; U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; z = [(p - cam) @ F3 for p in P]; dl = abs(U @ F3) + abs(V @ F3); dep = sum(z) / 4
        if min(z) <= 1 or (dl <= .05): continue
        proj = lambda p: (lambda q: np.array([480 + 480 * q[0] / q[3], 360 - 360 * q[1] / q[3]]))((p - cam) @ VP[:3]); whole = clip([proj(p) for p in P])
        if whole < 1: continue
        if t0 not in TX: a = dxt(m, t0, w, h, fm == 0x88); TX[t0] = a
        nx, ny = round(1 / cw), round(1 / ch); a = int(u0 * nx + .01) + nx * int(v0 * ny + .01); b = int(g0 * nx + .01) + nx * int(k0 * ny + .01)
        cwx, chx = w // nx, h // ny; cell = lambda T, q: T[(q // nx) * chx:(q // nx + 1) * chx, (q % nx) * cwx:(q % nx + 1) * cwx]
        alpha, col = TX[t0][0], TX[t0][1] if len(TX[t0]) > 1 else None; add = G.get(0x318, 0) & 0xffff == 1
        A = np.maximum(cell(alpha, a), cell(alpha, b)); M = A > 0; q = PIC.setdefault((t0, w, h, fm, add, nx, ny), [0, 0., 0., 0., 0., collections.Counter(), G.get(0x1a20, 0)])
        base = P[1]; EU = P[2] - P[1]; EV = P[0] - P[1]; at = lambda s, t: proj(base + EU * s + EV * t); quad = lambda x0, y0, x1, y1: clip([at(x0, y1), at(x0, y0), at(x1, y0), at(x1, y1)])
        def bx(M):
            ys, xs = np.nonzero(M)
            return 0 if not len(ys) else quad(max(0, (xs.min() - 1) / cwx), max(0, (ys.min() - 1) / chx), min(1, (xs.max() + 2) / cwx), min(1, (ys.max() + 2) / chx))
        q[0] += 1; q[1] += whole; q[2] += bx(M); q[3] += M.mean() * whole; q[5]['depth %d..' % (min(z) // 10 * 10)] += int(whole)
        if col is not None: c2 = np.maximum(cell(col, a), cell(col, b)); c2 = c2.max(2) if c2.ndim == 3 else c2; q[4] += bx(c2 > 0)
for k, q in sorted(PIC.items(), key=lambda q: -q[1][1]): print('pic %x %dx%d fmt %x additive %s grid %dx%d: %d sprites, %.0f k pixels, box over alpha %.2f, alpha > 0 %.2f, box over colour %.2f  least depth: %s' % (*k, q[0], q[1] / 1e3, q[2] / q[1], q[3] / q[1], q[4] / q[1], dict(q[5].most_common(6))))
