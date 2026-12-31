"""tiles.py rec: what could be saved on top of the boxes: screen area (clipped to the picture) of every effect sprite: whole, box (part 'fxtrim'), only the tiles of a 4x4 / 8x8 / 16x16 grid that are not empty (with the margin of 3 pixels), greedy rectangles over these tiles, hull with 8 corners"""
import sys; REC = sys.argv[1]; sys.argv = ['trim3.py', REC]
from trim3 import *
from cells import dxt, level
m, D = draws(REC); FX, FY = 565.0, 754.0; TX = {}
def clip(P):
    """area of a polygon (n x 2) inside of 960 x 720"""
    for ax, lim, sg in ((0, 0, 1), (0, 960, -1), (1, 0, 1), (1, 720, -1)):
        Q = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; da, db = sg * (a[ax] - lim), sg * (b[ax] - lim)
            if da >= 0: Q.append(a)
            if (da < 0) != (db < 0): t = da / (da - db); Q.append(a + t * (b - a))
        P = Q
        if len(P) < 3: return 0.0
    P = np.array(P); x, y = P[:, 0], P[:, 1]; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
def rects(M):
    """greedy rectangles over a tile mask -> list (x0, y0, x1, y1) (may not overlap)"""
    M = M.copy(); n = M.shape[0]; R = []
    while M.any():
        best = None
        for y in range(n):
            for x in range(n):
                if not M[y, x]: continue
                w = 1
                while x + w < n and M[y, x + w]: w += 1
                h = 1; ww = w
                while y + h < n:
                    z = 0
                    while z < ww and M[y + h, x + z]: z += 1
                    if not z: break
                    if ww * h > (best[0] if best else 0): best = (ww * h, x, y, x + ww, y + h)
                    ww = z; h += 1
                if ww * h > (best[0] if best else 0): best = (ww * h, x, y, x + ww, y + h)
        _, x0, y0, x1, y1 = best; R.append((x0, y0, x1, y1)); M[y0:y1, x0:x1] = False
    return R
tot = np.zeros(8); per = {}; big = []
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
        proj = lambda p: (lambda q: np.array([480 + 480 * q[0] / q[3], 360 - 360 * q[1] / q[3]]))((p - cam) @ VP[:3] )
        if dl > .05 or dep < 1:
            z = [(p - cam) @ F3 for p in P]
            if min(z) <= 1: continue
            a = clip([proj(p) for p in P]); tot[0] += a; tot[1:] += a; continue
        base = P[1]; EU = P[2] - P[1]; EV = P[0] - P[1]; at = lambda s, t: proj(base + EU * s + EV * t); quad = lambda x0, y0, x1, y1: clip([at(x0, y1), at(x0, y0), at(x1, y0), at(x1, y1)])
        nx, ny = round(1 / cw), round(1 / ch); a = int(u0 * nx + .01) + nx * int(v0 * ny + .01); b = int(g0 * nx + .01) + nx * int(k0 * ny + .01); whole = quad(0, 0, 1, 1)
        if whole < 1: continue
        if w // nx < 8 or h // ny < 8: tot += whole; continue
        if t0 not in TX: TX[t0] = dxt(m, t0, w, h, fm == 0x88)[0] > 0
        cwx, chx = w // nx, h // ny; cell = lambda q: TX[t0][(q // nx) * chx:(q // nx + 1) * chx, (q % nx) * cwx:(q % nx + 1) * cwx]; M = cell(a) | cell(b)
        mg = 3 * dep / (2 * min(np.linalg.norm(U), np.linalg.norm(V)) * FX)      # margin as part of the sprite
        ys, xs = np.nonzero(M); r = [whole]
        if not len(ys): r += [0] * 7
        else:
            x0, x1, y0, y1 = max(0, xs.min() / cwx - mg), min(1, (xs.max() + 1) / cwx + mg), max(0, ys.min() / chx - mg), min(1, (ys.max() + 1) / chx + mg); r.append(quad(x0, y0, x1, y1)); nr = []
            for n in (4, 8, 16):
                T = np.zeros((n, n), bool)
                for ty in range(n):
                    for tx in range(n):
                        a0, a1, b0, b1 = tx / n - mg, (tx + 1) / n + mg, ty / n - mg, (ty + 1) / n + mg; T[ty, tx] = M[max(0, int(b0 * chx)):max(0, int(np.ceil(b1 * chx))), max(0, int(a0 * cwx)):max(0, int(np.ceil(a1 * cwx)))].any()
                r.append(sum(quad(tx / n, ty / n, (tx + 1) / n, (ty + 1) / n) for ty in range(n) for tx in range(n) if T[ty, tx])); nr.append(len(rects(T)) if n < 16 else 0)
            r += [nr[0], nr[1], M.mean() * whole]
        r = np.array(r, float); tot += [r[0], min(r[0], r[1]), min(r[1], r[2]), min(r[1], r[3]), min(r[1], r[4]), 0, 0, r[7]]; big.append((r[0], d['n'], '%x' % t0, a, b, r, dep))
print(REC, 'screen area of the sprites (before the depth test): whole %.2f M, box %.2f, tiles 4x4 %.2f, 8x8 %.2f, 16x16 %.2f, texels that are not empty %.2f' % tuple(tot[[0, 1, 2, 3, 4, 7]] / 1e6))
big.sort(key=lambda q: -q[0])
for q in big[:22]: r = q[5]; print('  draw %d pic %s cells %d %d  area %7.0f  box %.2f  4x4 %.2f (%d rect)  8x8 %.2f (%d rect)  16x16 %.2f  filled %.2f  depth %.0f' % (q[1], q[2], q[3], q[4], r[0], r[1] / r[0], r[2] / r[0], r[5], r[3] / r[0], r[6], r[4] / r[0], r[7] / r[0], q[6]))
