"""area2.py frame3 frame2: drawn sprite area (before the depth test, clipped to 960x720) of the game, the first form, the second form of the author and my corrected second form, with the tables written by the machine code"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, struct, pickle, collections, numpy as np; sys.dont_write_bytecode = True; H = '@BO3@/build/wf2/attack_sprite/'; sys.path[:0] = [H, '@BO3@/build/wf2/mem']; A = sys.argv[1:] or ['frame3', 'frame2']; sys.argv = ['x', A[0]]
from sprite import draws, half
from marg0 import clip, vec
T1 = pickle.load(open(H + 'x/tab_old_fire.pkl', 'rb'))[1]; T1n = pickle.load(open(H + 'x/tab_new_fire.pkl', 'rb'))[1]; T2o = pickle.load(open(H + 'x/tab2_old_fire.pkl', 'rb'))[1]; T2n = pickle.load(open(H + 'x/tab2_new_fire.pkl', 'rb'))[1]
TAN = max(.849049, 16 / 9 * .47759)
V = [('first form, author (F .48)', 1, T1, .48), ('first form, corrected (F .6875)', 1, T1n, .6875), ('second form, author (F .48)', 2, T2o, .48), ('second form, corrected, 3.3 px by the camera', 2, T2n, .44 * TAN), ('second form, corrected, fixed F .6875', 2, T2n, .6875), ('second form, corrected, 3.0 px', 2, T2n, .4 * TAN), ('second form, corrected, 0 px (limit)', 2, T2n, 0)]
def entry(z, k, al): r = z & 31; return ((k << r | k >> (32 - r)) & 0xffffffff & 7) + min(32 if not al else 8 - al.bit_length(), z >> 5 & 7)
if __name__ == '__main__':
    for rec in A:
        m, D = draws(rec); tot = 0.0; n = 0; new = np.zeros(len(V)); cut = np.zeros(len(V), int); cls = collections.Counter()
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
                U = (P[2] - P[1]) / 2; V_ = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; xy = lambda s: (480 + 480 * s[0] / s[3], 360 - 360 * s[1] / s[3]); a0 = clip([xy(s) for s in S]); tot += a0; n += 1
                H_ = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H_[1]; cw, ch = H_[2][0] - u0, H_[0][1] - v0; D_ = c - cam; z = D_ @ F3; uf, vf = U @ F3, V_ @ F3; s = abs(uf) + abs(vf); ok = 0 < cw <= 1.01 and 0 < ch <= 1.01
                flat = s < .0498 and z > 1; free = raw[38] == 0 and z - s > 20; cls['parallel' if flat else 'turned, cut' if free else 'turned, soft edge' if raw[38] else 'turned, near'] += a0
                Wu = U - uf / z * D_; Wv = V_ - vf / z * D_; a_, b_, d_ = Wu @ Wu, Wv @ Wv, abs(Wu @ Wv); h2 = a_ * b_ - d_ * d_; MM = (z + s) * (1 + 2 * s / z) * np.sqrt((max(a_, b_) + d_) / h2) if h2 > 0 else 1e9; mi = min(np.linalg.norm(U), np.linalg.norm(V_))
                for j, (_, fo, tb, F) in enumerate(V):
                    T = None
                    if ok and (flat or (fo == 2 and free)):
                        nx, ny = round(1 / cw), round(1 / ch); near = lambda x: int(x + .01); a = near(u0 * nx) + nx * near(v0 * ny); b = near(g0 * nx) + nx * near(k0 * ny); E = tb.get((t0, nx, ny))
                        if E:
                            ea, eb = (a >> E[1] & 7, b >> E[1] & 7) if fo == 1 else (entry(E[1], a, raw[19]), entry(E[1], b, raw[19]))
                            T = list(map(min, E[0][ea], E[0][eb])); r = max(w * ny, h * nx) / min(w * ny, h * nx); mg = int(min(F * r * (z / max(mi, 1e-9) if fo == 1 else MM), 1e6)) + 1; T = [max(0, x - mg) / 128 for x in T]
                    if not T or not any(T): new[j] += a0; continue
                    cut[j] += 1; L, R, O, B = T[0], 1 - T[1], T[2], 1 - T[3]; c2 = c + U * (L + R - 1) + V_ * (O + B - 1); U2 = U * (R - L); V2 = V_ * (B - O); new[j] += clip([xy(scr(p)) for p in (c2 - U2 + V2, c2 - U2 - V2, c2 + U2 - V2, c2 + U2 + V2)])
        print(rec, n, 'sprites, screen area %.0f k pixels;' % (tot / 1e3), {k: '%.0f k' % (v / 1e3) for k, v in cls.items()})
        for (tx, *_), a, c in zip(V, new, cut): print('   %-46s area %.0f k = %.1f %% of the game, %d sprites cut' % (tx, a / 1e3, 100 * a / tot, c))
