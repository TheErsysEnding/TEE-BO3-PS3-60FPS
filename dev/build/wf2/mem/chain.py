"""chain.py rec: area of the big effect sprites when they are drawn as a chain of K trapezoids (K + 1 level lines, left and right border straight between two lines), table per picture cell, both animation pictures, margin for the filter; compared with the box of the second form"""
import sys; REC = sys.argv[1]; sys.argv = ['trim4.py', REC]
from trim4 import *
from boxes2 import alpha35, LIM
from cells import level
import collections
m, D = draws(REC); A35 = {}; T2 = {}; PIC = collections.defaultdict(collections.Counter); MINA = 20000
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
def outline(M, K):
    """M: rows x columns of the cell (True = not empty) -> left[K + 1], right[K + 1] in 1/128 (whole numbers), so that every texel + 1 texel around it lies inside of the chain; lines above / below the content repeat the first / last line"""
    h, w = M.shape; N = M.copy(); N[:, 1:] |= M[:, :-1]; N[:, :-1] |= M[:, 1:]; O = N.copy(); O[1:] |= N[:-1]; O[:-1] |= N[1:]; rows = np.nonzero(O.any(1))[0]
    if not len(rows): return None
    r0, r1 = rows[0], rows[-1]; res = []
    for side in (0, 1):
        B = O[:, ::-1] if side else O; c = np.where(B.any(1), B.argmax(1), 10 ** 6) * 128.0 / w      # free part per row
        # both edges of a row count (a row is as high as a texel)
        ys = np.concatenate([np.arange(h), np.arange(1, h + 1)]) / h * K; cs = np.concatenate([c, c]); ok = cs < 1e5; ys, cs = ys[ok], cs[ok]; j = np.minimum(ys.astype(int), K - 1); t = ys - j
        L = np.full(K + 1, 127.0)
        for q in range(K + 1):
            s = np.abs(ys - q) <= 1.0
            if s.any(): L[q] = cs[s].max()
        used = np.zeros(K + 1, bool); used[j] = True; used[j + 1] = True
        for it in range(400):
            v = (1 - t) * L[j] + t * L[j + 1] - cs; i = np.argmax(v)
            if v[i] <= 0.01: break
            n = (1 - t[i]) ** 2 + t[i] ** 2; L[j[i]] -= v[i] * (1 - t[i]) / n; L[j[i] + 1] -= v[i] * t[i] / n
        L = np.floor(np.maximum(L, 0)); f, l = np.nonzero(used)[0][[0, -1]]
        # the band in which the content starts / ends may be cut by the box: not wider inside than at its outer line
        L[f] = min(L[f], L[f + 1]); L[l] = min(L[l], L[l - 1]); L[:f] = L[f]; L[l + 1:] = L[l]; res.append(L)
    return np.array(res)
KS = (4, 6, 7, 8, 11, 15); OUT = {}
def lines(key, q, K, sw, mk):
    k = (key, q, K, sw)
    if k not in OUT: M = mk(q); OUT[k] = outline(M.T if sw else M, K)
    return OUT[k]
for d in D:
    G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
    if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31 or len(d['I']) % 6: continue
    t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f; mips = G[0x1a04] >> 16 & 15
    if fm not in (0x86, 0x88): continue
    C = d['C']; cam = vec(C, 411); VP = np.array([vec(C, i) for i in (372, 373, 374, 375)]); F3 = VP[:3, 3]; I = d['I']; proj = lambda p: (lambda q: np.array([480 + 480 * q[0] / q[3], 360 - 360 * q[1] / q[3]]))((p - cam[:3]) @ VP[:3])
    for k in range(0, len(I), 6):
        raw = m.b(0xc0000000 + o0 + 40 * I[k], 160)
        if raw is None: continue
        P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); H = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H[1]; cw, ch = H[2][0] - u0, H[0][1] - v0
        if cw <= 0 or ch <= 0 or cw > 1.01 or ch > 1.01: continue
        U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; dep = (c - cam[:3]) @ F3; dl = abs(U @ F3) + abs(V @ F3); al = raw[19]
        if min((p - cam[:3]) @ F3 for p in P) <= 1: continue
        whole = clip([proj(p) for p in P])
        if whole < 1: continue
        nx, ny = round(1 / cw), round(1 / ch); a = int(u0 * nx + .01) + nx * int(v0 * ny + .01); b = int(g0 * nx + .01) + nx * int(k0 * ny + .01); pc = PIC['%x %dx%d %d %s' % (t0, w // nx, h // ny, nx * ny, 'D1' if fm == 0x86 else 'D5')]; pc['n'] += 1; pc['whole'] += whole
        flat = dl < FLAT and dep > 1; free = raw[38] == 0 and dep - dl > 20; ok = (flat or free) and w // nx >= 8 and h // ny >= 8 and nx * ny <= 64 and G.get(0x314, 0) & 0xffff == 0x302
        names = ['%s%d' % (x, K) for K in KS for x in 'vhb']
        if not ok:
            for x in ['box'] + names: pc[x] += whole
            continue
        key = (t0, nx, ny)
        if key not in T2: T2[key] = table2(m, t0, w, h, fm == 0x88, mips, nx, ny); A35[t0] = alpha35(m, *level(t0, w, h, fm == 0x88, 0), fm == 0x88)
        E, sh, L = T2[key]; l = min(lev(al), L - 1); T = list(map(min, E[(a >> sh) * L + l], E[(b >> sh) * L + l])); r = max(w * ny, h * nx) / min(w * ny, h * nx); mg = int(min(margin(U, V, c - cam[:3], F3, K_ * r * 128 / (2 * FOC)) if 0 else min(margin(U, V, c - cam[:3], F3, 3.0 * r * 128 / (2 * FOC)), 1e6), 1e6)) + 1
        T = [max(0, x - mg) for x in T]; at = lambda s, t: proj(P[1] + (P[2] - P[1]) * s / 128 + (P[0] - P[1]) * t / 128); box = clip([at(T[0], 128 - T[3]), at(T[0], T[2]), at(128 - T[1], T[2]), at(128 - T[1], 128 - T[3])]); pc['box'] += box
        if box < MINA or mg > 16:
            for x in names: pc[x] += box
            continue
        pc['big'] += 1; pc['mg'] += mg; cwx, chx = w // nx, h // ny; lm = 35 * LIM[l] if L > 1 or l == 0 else 0; mk = lambda q: A35[t0][(q // nx) * chx:(q // nx + 1) * chx, (q % nx) * cwx:(q % nx + 1) * cwx] > lm
        for K in KS:
            ar = {}
            for sw in (0, 1):
                S = [lines((key, l), q, K, sw, mk) for q in (a, b)]; S = [s for s in S if s is not None]
                if not S: ar[sw] = 0.0; continue
                O = np.minimum.reduce(S); dd = np.abs(np.diff(O, axis=1)); z = np.zeros((2, 1)); sl = np.maximum(np.hstack([dd, z]), np.hstack([z, dd])) * K / 128
                X = np.maximum(0, np.floor(O - mg * (1 + 2 * sl))); t0_, t1_ = (T[2], 128 - T[3]) if not sw else (T[0], 128 - T[1]); s0_, s1_ = (T[0], T[1]) if not sw else (T[2], T[3]); X[0] = np.maximum(X[0], s0_); X[1] = np.maximum(X[1], s1_)
                y = np.clip(np.arange(K + 1) * 128 / K, t0_, t1_); A = 0.0; p = (lambda s, t: at(t, s)) if sw else at
                for j in range(K):
                    if y[j + 1] > y[j] and (X[0][j] + X[1][j] < 128 or X[0][j + 1] + X[1][j + 1] < 128): A += clip([p(X[0][j], y[j]), p(max(128 - X[1][j], X[0][j]), y[j]), p(max(128 - X[1][j + 1], X[0][j + 1]), y[j + 1]), p(X[0][j + 1], y[j + 1])])
                ar[sw] = min(A, box)
            pc['v%d' % K] += ar[0]; pc['h%d' % K] += ar[1]; pc['b%d' % K] += min(ar[0], ar[1])
KK = ['box'] + ['%s%d' % (x, K) for K in KS for x in 'vb']; T = collections.Counter()
for p, c in PIC.items(): T.update(c)
print(REC); print('%-26s %4s %7s ' % ('picture', 'n', 'whole k') + ' '.join('%5s' % k for k in KK) + '  big, mean margin')
for p, c in sorted(PIC.items(), key=lambda q: -q[1]['whole'])[:9] + [('all', T)]: print('%-26s %4d %7.1f ' % (p, c['n'], c['whole'] / 1e3) + ' '.join('%5.3f' % (c[k] / c['whole']) for k in KK) + '  %d %.1f' % (c['big'], c['mg'] / max(1, c['big'])))
