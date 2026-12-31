"""marg.py: how many sprite pixels are saved with which margin (screen area of every cut sprite, clipped to the picture, depth test not counted), frame1..3"""
import sys, struct, numpy as np; sys.dont_write_bytecode = True; sys.path[:0] = ['@BO3@/build/wf2/attack_sprite', '@BO3@/build/wf2/mem']; A = sys.argv[1:] or ['frame2', 'frame3']; sys.argv = ['x', A[0]]
from sprite import draws, half
from boxes import table
from trim3 import entries, vec
def clip(P):
    for ax, lim, s in ((0, 0, 1), (0, 960, -1), (1, 0, 1), (1, 720, -1)):
        Q = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]; da, db = s * (a[ax] - lim), s * (b[ax] - lim)
            if (da >= 0) != (db >= 0): t = da / (da - db); Q.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            if db >= 0: Q.append(b)
        P = Q
        if not P: return 0.0
    x = np.array([p[0] for p in P]); y = np.array([p[1] for p in P]); return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
KF = [(3, 565), (3, 400), (3, 282), (4.3, 400), (4.3, 282), (4.3, 200), (6, 282)]
for rec in A:
    m, D = draws(rec); TX = {}; tot = 0.0; par = 0.0; new = np.zeros(len(KF)); n = 0; ncut = np.zeros(len(KF), int); same = 0; diff = 0
    for d in D:
        G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
        if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31: continue
        t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f; mips = G[0x1a04] >> 16 & 15; I = d['I']
        if len(I) % 6: continue
        MV = np.array([vec(d['C'], i) for i in (376, 377, 378, 379)]); MP = np.array([vec(d['C'], i) for i in (372, 373, 374, 375)]); off = vec(d['C'], 392)
        def scr(p):
            q = p * off[3] + off[:3]; c = (q[0] * MV[0] + q[1] * MV[1] + q[2] * MV[2] + MV[3]); r = c @ MP; return r
        cam = vec(d['C'], 411); F3 = np.array([vec(d['C'], i)[3] for i in (372, 373, 374)])
        for k in range(0, len(I), 6):
            q = [I[k], I[k + 1], I[k + 2], I[k + 4]]
            if I[k + 3] != I[k + 2] or I[k + 5] != I[k] or q != list(range(q[0], q[0] + 4)): continue
            raw = m.b(0xc0000000 + o0 + 40 * q[0], 160)
            if raw is None: continue
            P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); S = np.array([scr(p) for p in P])
            U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2
            if (S[:, 3] <= .5).any(): continue
            xy = lambda s: (480 + 480 * s[0] / s[3], 360 - 360 * s[1] / s[3]); a0 = clip([xy(s) for s in S]); tot += a0; n += 1
            H = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H[1]; cw, ch = H[2][0] - u0, H[0][1] - v0; dep = S[:, 3].mean(); dl = S[:, 3].max() - S[:, 3].min(); mi = min(np.linalg.norm(U), np.linalg.norm(V)); ok = 0
            if fm in (0x86, 0x88) and 0 < cw <= 1.01 and 0 < ch <= 1.01 and dl < .05 and dep > 1:
                nx, ny = round(1 / cw), round(1 / ch); near = lambda x: int(x + .01); a = near(u0 * nx) + nx * near(v0 * ny); b = near(g0 * nx) + nx * near(k0 * ny); key = (t0, w, h, nx, ny)
                if key not in TX: TX[key] = entries(table(m, t0, w, h, fm == 0x88, mips, nx, ny), nx, ny) if w // nx >= 8 and h // ny >= 8 and nx * ny <= 64 else ([(0,) * 4] * 8, 0)
                E, sh = TX[key]; T = list(map(min, E[a >> sh & 7], E[b >> sh & 7])); r = max(w * ny, h * nx) / min(w * ny, h * nx); ok = any(T)
            if not ok: new += a0; continue
            par += a0
            for j, (K, FOC) in enumerate(KF):
                mg = int(min(K * r * 128 / (2 * FOC) * dep / max(mi, 1e-9), 1e6)) + 1; X = [max(0, x - mg) / 128 for x in T]
                if not any(X): new[j] += a0; continue
                ncut[j] += 1; L, R, O, B = X[0], 1 - X[1], X[2], 1 - X[3]; c2 = c + U * (L + R - 1) + V * (O + B - 1); U2 = U * (R - L); V2 = V * (B - O)
                new[j] += clip([xy(scr(p)) for p in (c2 - U2 + V2, c2 - U2 - V2, c2 + U2 - V2, c2 + U2 + V2)])
    print(rec, n, 'sprites, screen area %.0f k pixels; with a table %.0f k' % (tot / 1e3, par / 1e3))
    for (K, FOC), a, c in zip(KF, new, ncut): print('   margin %.1f px at focal %d (F %.3f; %.1f px in the normal view): area %.0f k = %.1f %% of the game, %d sprites cut' % (K, FOC, K * 64 / FOC, K * 565 / FOC, a / 1e3, 100 * a / tot, c))
