"""rnd.py exe[,exe...] cases seed [world sizes] [zoom]: random triangles through the real culling program (emulator, exact arithmetic). One surface of the snapshot r20 (1734 corners with 1 to 4 weights, 2914 triangles) gets random bones
(turned, scaled 0.3 to 3, half of them mirrored), random weights and corners that are placed on purpose: triangles of 0.01 to 3000 pixels, most of them seen almost from the edge, from 0.05 units before the eye to 3000 units away, many
crossing the near plane or behind the eye, inside, at the border and outside of the picture. Every triangle that is left out is judged by ref.py (chip arithmetic: figures and weapon, three kinds of rounding)."""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import ref, copy, collections, time
w0 = World('r20'); x0 = w0.S[-1]; w = copy.copy(w0); w.F = [w0.F[x0.fig]]; w.S = [x for x in w0.S if x.fig == x0.fig]; F0 = w.F[0]; off = F0[0][1]; LN = max(e[1] + 48 * e[3] for e in F0) - off; NP = (LN + 127) >> 7; MA = w.pool + ROOM + (off >> 7) * 144; HEADS = w.m.arr(MA, 36 * NP).astype(np.uint32).reshape(-1, 36)[:, :4]
q0 = w.m.arr(x0.adr, 28).astype(np.uint32); b0 = w.m.arr(int(q0[12]), 20).astype(np.uint32); PA = (int(b0[13]) & 0x7fffffff) + 0x30000000 + int(q0[8]); WA = (int(b0[15]) & 0x7fffffff) + 0x30000000 + 8 * int(q0[17]); a_ = int(q0[10]); IA = ((a_ - 0xc0000000 if a_ >> 30 == 3 else a_ - 0x30000000) if x0.fl & 0x400 else (a_ + int(b0[16])) & 0x7fffffff) + 0x30000000; RAWP = w.m.arr(PA, 8 * x0.nv, '>i2').reshape(-1, 8).copy()
assert (RAWP[:, :3] == x0.P).all(); NV, NT = x0.nv, x0.nt
def case(r, E, zoom):
    z = 1.0 if not zoom or r.random() < .5 else math.exp(r.uniform(-.5, 2.4)); d = r.normal(size=3); d /= np.linalg.norm(d); eye = f32(d * E * r.uniform(.6, 1)); org = f32(eye + r.normal(size=3) * r.choice([0, .1, 2])); rec = camera(eye, r.uniform(-180, 180), r.uniform(-88, 88), r.uniform(-180, 180) * r.integers(0, 2), 1.177786 * z, 2.093842 * z)
    n = x0.nb; A = r.normal(size=(n, 3, 3)); U, _, Vt = np.linalg.svd(A); R = np.einsum('nij,njk->nik', U, Vt); R *= np.sign(np.linalg.det(R))[:, None, None] * r.choice([-1, 1], n)[:, None, None]; S = np.exp(r.uniform(-1.2, 1.1, (n, 1, 3))) if r.random() < .5 else np.exp(r.uniform(-1.2, 1.1, (n, 1, 1))) * np.ones((1, 1, 3)); R = R * S; M = np.zeros((n, 3, 4)); M[:, :, :3] = R
    ext = math.exp(r.uniform(0, 6)); M[:, :, 3] = r.normal(size=(n, 3)) * ext; M = f32(M); sc = 2.0 ** -r.integers(3, 13); og = f32(r.normal(size=3) * 20)
    c = np.cumsum(x0.cnt); K = np.searchsorted(c, np.arange(NV), side='right') + 1; wt = np.zeros((NV, 4)); bn = r.integers(0, n, (NV, 4))
    for k in (1, 2, 3, 4):
        s = np.nonzero(K == k)[0]; g = r.integers(1, 254, (len(s), 3)); g = np.sort(g, 1)
        if k == 1: wt[s, 0] = 255
        if k == 2: wt[s, 0] = g[:, 0]; wt[s, 1] = 255 - g[:, 0]
        if k == 3: g[:, 1] = np.maximum(g[:, 1], g[:, 0] + 1); wt[s, 0] = g[:, 0]; wt[s, 1] = g[:, 1] - g[:, 0]; wt[s, 2] = 255 - g[:, 1]
        if k == 4: g[:, 1] = np.minimum(np.maximum(g[:, 1], g[:, 0] + 1), 253); g[:, 2] = np.maximum(g[:, 2], g[:, 1] + 1); g[:, 0] = np.minimum(g[:, 0], g[:, 1] - 1); g[:, 0] = np.maximum(g[:, 0], 1); wt[s, 0] = g[:, 0]; wt[s, 1] = g[:, 1] - g[:, 0]; wt[s, 2] = g[:, 2] - g[:, 1]; wt[s, 3] = 255 - g[:, 2]
        bn[np.ix_(s, np.arange(k, 4))] = 0
    assert (wt.sum(1) == 255).all() and (wt >= 0).all()
    # wished places of the corners: triangle k has the corners i0[k]..: pairs of neighbours in a random order, so all numbers of weights are mixed
    p = r.permutation(NV); nt = NV // 3; T = p[:3 * nt].reshape(-1, 3); V = F32(rec[:16]).reshape(4, 4)[:3, :3]; fx, fy = F32(rec[[16, 21]]); dist = np.exp(r.uniform(math.log(.05), math.log(3000), nt)); dist = np.where(r.random(nt) < .4, r.uniform(3, 12, nt), dist); wx, wy = r.uniform(-1.15, 1.15, nt), r.uniform(-1.15, 1.15, nt); sz = np.exp(r.uniform(math.log(.01), math.log(3000), nt)); u = sz / 480 / fx * dist
    a = r.uniform(0, 2 * np.pi, nt); dr = np.stack([np.cos(a), np.sin(a)], 1); dep = r.normal(size=(nt, 3)) * r.choice([0, 1, 3, 10], nt)[:, None]; al = r.uniform(-1, 1, (nt, 3)); thin = np.where(r.random(nt) < .75, 10.0 ** r.uniform(-6, -1, nt), 1.0); ac = r.uniform(-1, 1, (nt, 3)) * thin[:, None]; Z = dist[:, None] + dep * u[:, None]; X = (wx / fx)[:, None] * Z + (al * dr[:, :1] - ac * dr[:, 1:]) * u[:, None]; Y = (wy / fy)[:, None] * Z + (al * dr[:, 1:] + ac * dr[:, :1]) * u[:, None]
    G = np.zeros((NV, 3)); G[T.reshape(-1)] = np.stack([X, Y, Z], 2).reshape(-1, 3) @ V.T; G = G + eye - org; BM = sum((wt[:, k] / 255)[:, None, None] * M[bn[:, k]] for k in range(4)); loc = np.linalg.lstsq(np.eye(3), np.zeros(3), rcond=None)[0]; cd = np.linalg.cond(BM[:, :, :3]); L = np.zeros((NV, 3)); ok = cd < 1e6; L[ok] = np.linalg.solve(BM[ok][:, :, :3], (G[ok] - BM[ok][:, :, 3])[:, :, None])[:, :, 0]
    P = np.clip(np.rint((L - og) / sc), -32768, 32767); I = np.concatenate([T, r.integers(0, NV, (NT - nt, 3))]); I = I[r.permutation(NT)]; return rec, org, M, og, sc, P, wt, bn, I
def put(q, c):
    rec, org, M, og, sc, P, wt, bn, I = c; m = np.zeros(NP * 32, np.uint32); o = (x0.mat - off) // 4; m[o:o + 12 * x0.nb] = U32(M.reshape(-1)); z = np.concatenate([HEADS, m.reshape(-1, 32)], 1); q.M(MA, z.astype('>u4').tobytes()); h = q0.copy(); h[:4] = U32(np.append(og, sc)); q.M(x0.adr, h.astype('>u4').tobytes()); R = RAWP.copy(); R[:, :3] = P; q.M(PA, R.astype('>i2').tobytes()); q.M(WA, np.concatenate([wt, bn], 1).astype('u1').tobytes()); q.M(IA, I.astype('>u2').tobytes())
def alle(c):
    rec, org, M, og, sc, P, wt, bn, I = c; a = ref.All.__new__(ref.All); a.P, a.W, a.B, a.sc, a.og, a.T = P, wt, bn, np.full(NV, sc), np.tile(og, (NV, 1)), I; return a
def judge(c, g, modes='nzf'):
    """triangles that are left out (mask g) although the chip could paint them: for every kind of rounding, figure and weapon"""
    rec, org, M = c[:3]; a = alle(c); c379 = fs(org, F32(rec[64:67])); O = {}; k = np.nonzero(g)[0]
    for weapon, near in ((False, 4.0), (True, .1)):
        for m in modes: H = ref.chip(a, M, chipmat(rec, weapon), c379, m); F, P, cr = ref.judge(H, a.T[k], near); O[weapon, m] = (k[F], cr[F], P[F], H)
    return O
def run(exe, C, keep=False):
    s = msim.Script(); w.base(s, open(ME + '/sim/%s.bin' % exe, 'rb').read())
    for c in C: w.one(s, c[0], c[1], 0x10000, extra=lambda q: put(q, c))
    O, txt, rc = msim.run('', w.regs, s, 'rnd', exe='/tmp/aob_' + exe, env=dict(SECS=600)); assert rc == 0, txt[-800:]; G = []; j = w.S.index(x0)
    for i, c in enumerate(C):
        tab = np.frombuffer(O[5 * i + 2][2], '>u4'); mem = np.frombuffer(O[5 * i + 3][2], '>u4'); v = int(tab[x0.slot]); I = c[8]
        if v == 0x20000: G.append(np.ones(NT, bool)); continue
        b_ = w.pool + w.used; d = mem[(0x30000000 + (v & 0x1ffffffc) - b_) // 4:]; n = int(d[7]) >> 18 & 0x7ff; t = sum((int(q) >> 24) + 1 for q in d[8:8 + n]); assert d[4] & 1, 'full list'; G.append(removed(I, np.frombuffer(O[5 * i + 3][2], '>u2', t, 0x30000000 + int(d[3]) - b_).reshape(-1, 3).astype(np.int64)))
    return G
if __name__ == '__main__':
    exes = ARG[0].split(','); n, seed = int(ARG[1]), int(ARG[2]); Es = [float(v) for v in ARG[3].split(',')] if len(ARG) > 3 else [0, 5000, 60000]; zoom = int(ARG[4]) if len(ARG) > 4 else 1
    for E in Es:
        r = np.random.default_rng(seed); T = {e: collections.Counter() for e in exes}; W = {e: [] for e in exes}; t0 = time.time()
        for k in range(0, n, 20):
            C = [case(r, E, zoom) for _ in range(min(20, n - k))]
            for e in exes:
                for i, g in enumerate(run(e, C)):
                    T[e]['triangles'] += NT; T[e]['left out'] += int(g.sum())
                    for (wp, m), (idx, cr, P, H) in judge(C[i], g).items():
                        T[e]['%s %s' % ('weapon' if wp else 'figure', m)] += len(idx); T[e]['with a sample'] += int(P.sum()); W[e] += [(float(x), 'weapon' if wp else 'figure', m, bool(p), H[C[i][8][j], 3].round(2).tolist()) for j, x, p in zip(idx, cr, P)]
            # how many could be left out in truth (figures, middle rounding)
            for c in C: H = ref.chip(alle(c), c[2], chipmat(c[0]), fs(c[1], F32(c[0][64:67])), 'n'); T[exes[0]]['front side near the picture (figure)'] += int(ref.judge(H, c[8], 4.0, exact=False)[0].sum())
        for e in exes: print('world size', E, e, dict(T[e]), '%.0f s' % (time.time() - t0)); print('     largest wrong ones (area * 2 in pixels, rounding, covers a sample, w):', sorted(W[e], key=lambda v: -(v[0] if v[0] == v[0] else 1e9))[:3], flush=True)
