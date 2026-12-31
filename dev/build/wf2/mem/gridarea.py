"""gridarea.py rec: what a mesh of g x g tiles per sprite would leave of the area of the effect sprites (clipped to the picture), only tiles with something in them (with the margin of the second form, both animation pictures, brightness level of the sprite),
for sprites of at least MINA pixels; also: corners the mesh needs, and how many sprites it are"""
import sys; REC = sys.argv[1]; sys.argv = ['trim4.py', REC]
from trim4 import *
from boxes2 import alpha35, LIM
from cells import level
import collections
m, D = draws(REC); A35 = {}; T2 = {}; tot = collections.Counter(); PIC = collections.defaultdict(collections.Counter); GS = (4, 8, 16); MINA = (3000, 10000, 30000)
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
        if min((p - cam[:3]) @ F3 for p in P) <= 1: tot['near'] += 1; continue
        whole = clip([proj(p) for p in P])
        if whole < 1: continue
        nx, ny = round(1 / cw), round(1 / ch); a = int(u0 * nx + .01) + nx * int(v0 * ny + .01); b = int(g0 * nx + .01) + nx * int(k0 * ny + .01); pc = PIC['%x %dx%d %s' % (t0, w // nx, h // ny, 'D1' if fm == 0x86 else 'D5')]; pc['n'] += 1; pc['whole'] += whole
        flat = dl < FLAT and dep > 1; free = raw[38] == 0 and dep - dl > 20; ok = (flat or free) and w // nx >= 8 and h // ny >= 8 and nx * ny <= 64 and G.get(0x314, 0) & 0xffff == 0x302
        def rest(x):
            pc['box'] += x
            for g in GS:
                for q in MINA: pc['g%d/%d' % (g, q // 1000)] += x
        if not ok: pc['uncut'] += whole; rest(whole); continue
        key = (t0, nx, ny)
        if key not in T2: T2[key] = table2(m, t0, w, h, fm == 0x88, mips, nx, ny); A35[t0] = alpha35(m, *level(t0, w, h, fm == 0x88, 0), fm == 0x88)
        E, sh, L = T2[key]; l = min(lev(al), L - 1); T = list(map(min, E[(a >> sh) * L + l], E[(b >> sh) * L + l])); r = max(w * ny, h * nx) / min(w * ny, h * nx); mg = int(min(margin(U, V, c - cam[:3], F3, K * r * 128 / (2 * FOC)), 1e6)) + 1; T = [max(0, x - mg) for x in T]; X = [T[0] / 128, 1 - T[1] / 128, T[2] / 128, 1 - T[3] / 128]
        at = lambda s, t: proj(P[1] + (P[2] - P[1]) * s + (P[0] - P[1]) * t); quad = lambda x0, y0, x1, y1: clip([at(x0, y1), at(x0, y0), at(x1, y0), at(x1, y1)]); box = quad(X[0], X[2], X[1], X[3]); pc['box'] += box
        cwx, chx = w // nx, h // ny; cell = lambda q: A35[t0][(q // nx) * chx:(q // nx + 1) * chx, (q % nx) * cwx:(q % nx + 1) * cwx]; lm = 35 * LIM[l] if L > 1 or l == 0 else 0
        if box > MINA[0]:
            M = (cell(a) > lm) | (cell(b) > lm); I2 = np.zeros((chx + 1, cwx + 1), int); I2[1:, 1:] = M.cumsum(0).cumsum(1); em = mg / 128
        for g in GS:
            if box <= MINA[0]:
                for q in MINA: pc['g%d/%d' % (g, q // 1000)] += box
                continue
            area = 0; pts = set(); nq = 0
            for i in range(g):
                for j in range(g):
                    x0, x1, y0, y1 = [X[0] + (X[1] - X[0]) * e / g for e in (j, j + 1)] + [X[2] + (X[3] - X[2]) * e / g for e in (i, i + 1)]
                    c0, c1, r0, r1 = max(0, int(np.floor((x0 - em) * cwx)) - 1), min(cwx, int(np.ceil((x1 + em) * cwx)) + 1), max(0, int(np.floor((y0 - em) * chx)) - 1), min(chx, int(np.ceil((y1 + em) * chx)) + 1)
                    if I2[r1, c1] - I2[r0, c1] - I2[r1, c0] + I2[r0, c0]: area += quad(x0, y0, x1, y1); pts |= {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}; nq += 1
            for q in MINA:
                kk = 'g%d/%d' % (g, q // 1000)
                if box > q: pc[kk] += area; pc['c' + kk] += len(pts); pc['s' + kk] += 1; pc['q' + kk] += nq
                else: pc[kk] += box
KK = ['box', 'uncut'] + ['g%d/%d' % (g, q // 1000) for g in GS for q in MINA]; T = collections.Counter()
for p, c in PIC.items(): T.update(c)
print(REC, 'near plane sprites left out:', tot['near']); print('%-22s %5s %8s ' % ('picture', 'n', 'whole k') + ' '.join('%6s' % k for k in KK) + '   sprites with a mesh (30k), corners g8, quads g8')
for p, c in sorted(PIC.items(), key=lambda q: -q[1]['whole'])[:16] + [('all', T)]: print('%-22s %5d %8.1f ' % (p, c['n'], c['whole'] / 1e3) + ' '.join('%6.3f' % (c[k] / c['whole']) for k in KK) + '   %d %d %d | 10k: %d %d %d | 3k: %d %d %d' % tuple(c[x + 'g8/' + y] for y in ('30', '10', '3') for x in 'scq'))
