"""area3.py rec: what could still be saved with sprites that are turned AND have a soft edge: area with the corrected tables, and how much their own depth (z/w worked out in the corners, then interpolated) would change"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
from area2 import *
for rec in A:
    m, D = draws(rec); L = []; tot = 0
    for d in D:
        G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
        if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31: continue
        t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; I = d['I']
        if len(I) % 6: continue
        MV = np.array([vec(d['C'], i) for i in (376, 377, 378, 379)]); MP = np.array([vec(d['C'], i) for i in (372, 373, 374, 375)]); off = vec(d['C'], 392)
        def scr(p): q = p * off[3] + off[:3]; return (q[0] * MV[0] + q[1] * MV[1] + q[2] * MV[2] + MV[3]) @ MP
        cam = vec(d['C'], 411)[:3]; F3 = np.array([vec(d['C'], i)[3] for i in (372, 373, 374)])
        for k in range(0, len(I), 6):
            q = [I[k], I[k + 1], I[k + 2], I[k + 4]]
            if I[k + 3] != I[k + 2] or I[k + 5] != I[k] or q != list(range(q[0], q[0] + 4)): continue
            raw = m.b(0xc0000000 + o0 + 40 * q[0], 160)
            if raw is None: continue
            P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); S = np.array([scr(p) for p in P])
            if (S[:, 3] <= .5).any(): continue
            U = (P[2] - P[1]) / 2; V_ = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; xy = lambda s: (480 + 480 * s[0] / s[3], 360 - 360 * s[1] / s[3]); a0 = clip([xy(s) for s in S]); tot += a0
            D_ = c - cam; z = D_ @ F3; uf, vf = U @ F3, V_ @ F3; s = abs(uf) + abs(vf)
            if s < .0498 or not raw[38]: continue
            H_ = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H_[1]; cw, ch = H_[2][0] - u0, H_[0][1] - v0
            nx, ny = round(1 / cw), round(1 / ch); near = lambda x: int(x + .01); a = near(u0 * nx) + nx * near(v0 * ny); b = near(g0 * nx) + nx * near(k0 * ny); E = T2n.get((t0, nx, ny)); new = a0; T = None
            Wu = U - uf / z * D_; Wv = V_ - vf / z * D_; a_, b_, d_ = Wu @ Wu, Wv @ Wv, abs(Wu @ Wv); h2 = a_ * b_ - d_ * d_; MM = (z + s) * (1 + 2 * s / z) * np.sqrt((max(a_, b_) + d_) / h2)
            if E:
                T = list(map(min, E[0][entry(E[1], a, raw[19])], E[0][entry(E[1], b, raw[19])])); r = max(w * ny, h * nx) / min(w * ny, h * nx); mg = int(min(.44 * TAN * r * MM, 1e6)) + 1; T = [max(0, x - mg) / 128 for x in T]
                if any(T): L_, R, O, B = T[0], 1 - T[1], T[2], 1 - T[3]; c2 = c + U * (L_ + R - 1) + V_ * (O + B - 1); U2 = U * (R - L_); V2 = V_ * (B - O); new = clip([xy(scr(p)) for p in (c2 - U2 + V2, c2 - U2 - V2, c2 + U2 - V2, c2 + U2 + V2)])
            L.append((a0, new, z, s, raw[38], raw[19], '%x' % t0, nx, ny, T, bool(E)))
    L.sort(key=lambda q: q[1] - q[0]); print(rec, 'all %.0f k, turned with a soft edge: %d sprites, %.0f k -> %.0f k' % (tot / 1e3, len(L), sum(q[0] for q in L) / 1e3, sum(q[1] for q in L) / 1e3)); [print('   area %.0f k -> %.0f k  depth %.0f +- %.1f  soft byte %d alpha %d picture %s %dx%d' % (q[0] / 1e3, q[1] / 1e3, *q[2:9]), 'table' if q[10] else '-', [round(x, 2) for x in q[9]] if q[9] else '') for q in L[:9]]
