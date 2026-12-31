"""mk1.py frame..: what could the marks per draw bring in a recorded picture?  Area of the sprites (clipped to the screen, depth not counted) by: does the material already say 'one picture' (live2.pkl through the address of the picture), what do the corners of the draw need (weight, fade distance)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, struct, pickle, collections; A = sys.argv[1:]; sys.argv = ['x', A[0]]; sys.dont_write_bytecode = True; sys.path[:0] = ['@BO3@/build/wf2/attack_sprite', '@BO3@/build/wf2/mem', '@BO3@/build/wf2/fpload']
import numpy as np
from sprite import draws, half
from trim3 import vec
from snapmem import Snap
S0 = Snap('fire'); u = S0.u32; PT = 0x14f2780; ok = lambda a: 0x10000 <= a < 0x40000000 and S0.ok(a, 4)
K = {n: (w, o, b) for m, n, a, w, o, b, same in pickle.load(open('@BO3@/build/wf2/attack_fx/x/live2.pkl', 'rb'))}
ep, sz, en, *_ = [u(PT + 24 * 6 + 4 * k) for k in range(6)]; PIC = collections.defaultdict(set)
for i in range(en):
    m = ep + sz * i; n = u(m)
    if not ok(n) or not ok(u(m + 28)): continue
    try: nm = S0.cs(n, 80)
    except Exception: continue
    if nm not in K: continue
    t = u(m + 28)
    for j in range(u(m + 20) & 15):
        if S0.ok(t + 24 * j, 24) and u(t + 24 * j) == 0xa0ab1041 and ok(u(t + 24 * j + 12)): PIC[u(u(t + 24 * j + 12) + 4)].add(nm)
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
for rec in A:
    m, D = draws(rec); R = collections.Counter(); N = collections.Counter(); tot = 0; B = collections.Counter()
    for d in D:
        G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
        if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31: continue
        t0 = G[0x1a00] & 0x0fffffff; I = d['I']
        if len(I) % 6: continue
        nm = PIC.get(t0, set()); mo = {K[x][1] for x in nm}; MV = np.array([vec(d['C'], i) for i in (376, 377, 378, 379)]); MP = np.array([vec(d['C'], i) for i in (372, 373, 374, 375)]); off = vec(d['C'], 392); ar = 0; wt = False; fd = False
        for k in range(0, len(I), 6):
            q = [I[k], I[k + 1], I[k + 2], I[k + 4]]
            if q != list(range(q[0], q[0] + 4)): continue
            raw = m.b(0xc0000000 + o0 + 40 * q[0], 160)
            if raw is None: continue
            P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); s = np.array([((p * off[3] + off[:3]) @ MV[:3] + MV[3]) @ MP for p in P])
            for j in range(4): wt |= raw[40 * j + 36] > 0 and raw[40 * j + 20:40 * j + 24] != raw[40 * j + 24:40 * j + 28]; fd |= raw[40 * j + 38] > 0
            if (s[:, 3] <= .5).any(): continue
            ar += clip([(480 + 480 * v[0] / v[3], 360 - 360 * v[1] / v[3]) for v in s])
        key = ('material one' if mo == {1} else 'material two' if mo == {0} else 'material ?', 'draw two' if wt else 'draw one', 'soft' if fd else 'hard'); R[key] += ar; N[key] += 1; tot += ar
        if key[0] != 'material one' and not wt or not fd: B[tuple(sorted(nm))[:2], key[1:]] += ar
    print(rec, 'area %.0f k pixels' % (tot / 1e3))
    for k, v in R.most_common(): print('   %5.1f %%  %3d draws  %s' % (100 * v / tot, N[k], ' | '.join(k)))
    for k, v in B.most_common(8): print('      gains: %5.1f %% %s' % (100 * v / tot, k))
