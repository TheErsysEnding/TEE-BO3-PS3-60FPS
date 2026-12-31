"""alev.py rec: how much more could be cut from the effect sprites when also texels are left out whose alpha times the alpha of the corner colour rounds to 0 of 255 (they change nothing either):
screen area per picture: whole sprite, box over alpha > 0, box over alpha * corner alpha >= 0.5, the same for strips; thresholds in steps"""
import sys; REC = sys.argv[1]; sys.argv = ['mesh1.py', REC]
import io, contextlib
from trim3 import *
from cells import dxt, level
import collections
src = open('@BO3@/build/wf2/mem/mesh1.py').read(); exec(src[src.index('m, D = draws(REC)'):src.index('tot = collections')])
def go():
    TA = {}; PIC = collections.defaultdict(collections.Counter); AL = collections.Counter()
    LV = (0, 1, 2, 3, 5, 8, 12, 20, 32, 64, 128)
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
            if min(z) <= 1: continue
            whole = clip([proj(p) for p in P])
            if whole < 1: continue
            base = P[1]; EU = P[2] - P[1]; EV = P[0] - P[1]; at = lambda s, t: proj(base + EU * s + EV * t); quad = lambda x0, y0, x1, y1: clip([at(x0, y1), at(x0, y0), at(x1, y0), at(x1, y1)]); poly = lambda L: clip([at(*p) for p in L])
            nx, ny = round(1 / cw), round(1 / ch); a = int(u0 * nx + .01) + nx * int(v0 * ny + .01); b = int(g0 * nx + .01) + nx * int(k0 * ny + .01); pc = PIC['%x' % t0]
            col = [raw[40 * j + 16:40 * j + 20].hex() for j in range(4)]; al = raw[19]; same = len(set(col)) == 1; pc['same'] += same
            pc['whole'] += whole; pc['n'] += 1; cut = dl <= .05 and dep >= 1 and w // nx >= 8 and h // ny >= 8
            if not cut:
                for key in ('box', 'thr', 'q', 't4', 't8', 'box8'): pc[key] += whole
                pc['uncut'] += whole; continue
            if t0 not in TA: TA[t0] = dxt(m, t0, w, h, fm == 0x88)[0].astype(int)
            cwx, chx = w // nx, h // ny; cell = lambda q: TA[t0][(q // nx) * chx:(q // nx + 1) * chx, (q % nx) * cwx:(q % nx + 1) * cwx]; AA = np.maximum(cell(a), cell(b))
            lu, lv = np.linalg.norm(U), np.linalg.norm(V); mgx = 3 * dep / (2 * lu * FX) + 1 / cwx; mgy = 3 * dep / (2 * lv * FX) + 1 / chx
            def box(M):
                if not M.any(): return 0.0
                ys, xs = np.nonzero(M); return quad(max(0, xs.min() / cwx - mgx), max(0, ys.min() / chx - mgy), min(1, (xs.max() + 1) / cwx + mgx), min(1, (ys.max() + 1) / chx + mgy))
            lim = 0.5 * 255 / max(al, .5) if al else 256.0; AL[al // 16 * 16] += whole; pc['alpha*area'] += al * whole
            m0 = AA > 0; mt = AA >= lim; q = max(x for x in LV if x < lim) if lim > 0 else 0; mq = AA > q
            b0 = box(m0); bt = box(mt); pc['box'] += b0; pc['thr'] += bt; pc['q'] += box(mq); pc['filled0'] += m0.mean() * whole; pc['filledt'] += mt.mean() * whole
            for n in (4, 8):
                if whole < 1500 or not mt.any(): pc['t%d' % n] += bt; continue
                A, B = shape(mt, mgx, mgy, quad, poly, n, False), shape(mt, mgx, mgy, quad, poly, n, True); pc['t%d' % n] += min(bt, A[1], B[1])
    K = ['box', 'thr', 'q', 't4', 't8', 'uncut', 'filled0', 'filledt']; T = collections.Counter()
    for p, c in PIC.items(): T.update(c)
    print('%-10s %5s %8s %6s ' % ('picture', 'n', 'whole k', 'alpha') + ' '.join('%7s' % k for k in K))
    for p, c in sorted(PIC.items(), key=lambda q: -q[1]['whole'])[:16] + [('all', T)]: print('%-10s %5d %8.1f %6.0f ' % (p, c['n'], c['whole'] / 1e3, c['alpha*area'] / max(1, c['whole'] - c['uncut'])) + ' '.join('%7.3f' % (c[k] / c['whole']) for k in K), 'colour the same at all corners' if c['same'] == c['n'] else 'NOT the same colour: %d' % (c['n'] - c['same']))
    print('area by corner alpha:', {k: int(v / 1e3) for k, v in sorted(AL.items())})
go()
