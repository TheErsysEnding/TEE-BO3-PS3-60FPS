"""mesh1.py rec: how much screen area (clipped to the picture) of the effect sprites stays with finer shapes than a box: strips with own left / right border (steps), trapezoid strips (linear borders), best of both directions, n strips"""
import sys; REC = sys.argv[1]; sys.argv = ['trim3.py', REC]
from trim3 import *
from cells import dxt, level
import collections
m, D = draws(REC); FX, FY = 565.0, 754.0; TX = {}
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
NS = (2, 3, 4, 6, 8, 16)
def shape(M, mgx, mgy, quad, poly, n, swap):
    """M mask of the cell (rows, columns), margins as part of the cell; -> area with steps, with trapezoids"""
    if swap: M = M.T; mgx, mgy = mgy, mgx
    h, w = M.shape; rows = np.nonzero(M.any(1))[0]; y0, y1 = max(0, rows[0] / h - mgy), min(1, (rows[-1] + 1) / h + mgy); lo = np.where(M.any(1), M.argmax(1), w); hi = np.where(M.any(1), w - M[:, ::-1].argmax(1), 0)
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]; L = []; R = []
    for i in range(n):
        a, b = max(0, int((ys[i] - mgy) * h)), min(h, int(np.ceil((ys[i + 1] + mgy) * h))); l, r = lo[a:b].min(), hi[a:b].max()
        if r <= l: L.append(1.0); R.append(0.0)
        else: L.append(max(0, l / w - mgx)); R.append(min(1, r / w + mgx))
    q = (lambda x0, y0, x1, y1: quad(y0, x0, y1, x1)) if swap else quad
    st = sum(q(L[i], ys[i], R[i], ys[i + 1]) for i in range(n) if R[i] > L[i])
    LL = [min(L[max(0, j - 1):j + 1]) for j in range(n + 1)]; RR = [max(R[max(0, j - 1):j + 1]) for j in range(n + 1)]
    pt = (lambda x, y: (y, x)) if swap else (lambda x, y: (x, y))
    tr = sum(poly([pt(LL[i], ys[i]), pt(RR[i], ys[i]), pt(RR[i + 1], ys[i + 1]), pt(LL[i + 1], ys[i + 1])]) for i in range(n) if RR[i] > LL[i] or RR[i + 1] > LL[i + 1])
    return st, tr
tot = collections.Counter(); PIC = collections.defaultdict(collections.Counter)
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
        F3 = VP[:3, 3]; U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; dep = (c - cam) @ F3; dl = abs(U @ F3) + abs(V @ F3)
        proj = lambda p: (lambda q: np.array([480 + 480 * q[0] / q[3], 360 - 360 * q[1] / q[3]]))((p - cam) @ VP[:3])
        z = [(p - cam) @ F3 for p in P]
        if min(z) <= 1: tot['near'] += 1; continue
        whole = clip([proj(p) for p in P])
        if whole < 1: continue
        base = P[1]; EU = P[2] - P[1]; EV = P[0] - P[1]; at = lambda s, t: proj(base + EU * s + EV * t); quad = lambda x0, y0, x1, y1: clip([at(x0, y1), at(x0, y0), at(x1, y0), at(x1, y1)]); poly = lambda L: clip([at(*p) for p in L])
        nx, ny = round(1 / cw), round(1 / ch); a = int(u0 * nx + .01) + nx * int(v0 * ny + .01); b = int(g0 * nx + .01) + nx * int(k0 * ny + .01); pc = PIC['%x' % t0]
        pc['whole'] += whole; pc['n'] += 1; cut = dl <= .05 and dep >= 1 and w // nx >= 8 and h // ny >= 8
        if not cut:
            for key in ['box'] + ['%s%d' % (s, n) for n in NS for s in 'st']: pc[key] += whole
            pc['uncut'] += whole; continue
        if t0 not in TX: TX[t0] = dxt(m, t0, w, h, fm == 0x88)[0] > 0
        cwx, chx = w // nx, h // ny; cell = lambda q: TX[t0][(q // nx) * chx:(q // nx + 1) * chx, (q % nx) * cwx:(q % nx + 1) * cwx]; M = cell(a) | cell(b)
        lu, lv = np.linalg.norm(U), np.linalg.norm(V); mgx = 3 * dep / (2 * lu * FX) + 1 / cwx; mgy = 3 * dep / (2 * lv * FX) + 1 / chx      # 3 pixels + one texel of the filter, as part of the cell
        if not M.any(): pc['empty'] += whole; continue
        ys, xs = np.nonzero(M); box = quad(max(0, xs.min() / cwx - mgx), max(0, ys.min() / chx - mgy), min(1, (xs.max() + 1) / cwx + mgx), min(1, (ys.max() + 1) / chx + mgy)); pc['box'] += box
        for n in NS:
            if whole < 1500: pc['s%d' % n] += box; pc['t%d' % n] += box; continue
            A, B = shape(M, mgx, mgy, quad, poly, n, False), shape(M, mgx, mgy, quad, poly, n, True); pc['s%d' % n] += min(box, A[0], B[0]); pc['t%d' % n] += min(box, A[1], B[1])
        pc['filled'] += M.mean() * whole
K = ['box'] + ['%s%d' % (s, n) for s in 'st' for n in NS] + ['filled', 'uncut', 'empty']; T = collections.Counter()
for p, c in PIC.items(): T.update(c)
print(REC, 'near plane sprites left out:', tot['near']); print('%-10s %5s %8s ' % ('picture', 'n', 'whole k') + ' '.join('%6s' % k for k in K))
for p, c in sorted(PIC.items(), key=lambda q: -q[1]['whole'])[:14] + [('all', T)]: print('%-10s %5d %8.1f ' % (p, c['n'], c['whole'] / 1e3) + ' '.join('%6.3f' % (c[k] / c['whole']) for k in K))
