"""rnd.py [batches] [seed]: random triangles against the machine code of the filter. Every batch = one random camera (turned freely, zoom 0.7 .. 10) and about 40 draws with random models (place, turn, size, whole or float corners, back sides drawn or not),
together about 300,000 triangles from 0.02 to 1000 pixels, thin ones, ones at the borders of the picture and close to the eye.
Every triangle that the filter leaves out is calculated again in four ways: exactly (double), with 32 bit numbers rounded to nearest, with 32 bit numbers cut off, with 32 bit numbers and a coarse 1/w (2^-20 wrong);
the corners are then rounded to 1/4096 pixel like the chip does and the simulator's rule decides: it is allowed to be missing only when it shows its back (and backs are not drawn) or when no pixel centre lies in its box.
Also: the largest distance between the four calculations in parts of the tolerance (must stay far below 1), and the free movement (must be at least the tolerance)."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, struct, collections, time, numpy as np; NB = int(sys.argv[1]) if len(sys.argv) > 1 else 4; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/models/v2']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import numba as nb, msim; from msim import P32
H = '@BO3@/build/wf2/models/v2/'; SYM = {l.split()[2]: int(l.split()[0], 16) for l in open(H + 'filt/filt.sym') if len(l.split()) == 3}; FD, OUT, BLOB, LSC, POOL, VB, IB, VP = 0x30000000, 0x30200000, 0x27000, 0x20000, 0x30800000, 0x31000000, 0x32000000, 0x30f00000; F = lambda v: struct.unpack('>I', struct.pack('>f', v))[0]
@nb.njit(cache=True)
def seen(X, Y, cull, vw, vh, out):
    """1 = this triangle may give a pixel (corners in 1/4096 pixel, floats with whole values), 0 = never"""
    for t in range(X.shape[0]):
        x0, x1, x2, y0, y1, y2 = X[t, 0], X[t, 1], X[t, 2], Y[t, 0], Y[t, 1], Y[t, 2]; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); e = (abs(x1 - x0) * abs(y2 - y0) + abs(x2 - x0) * abs(y1 - y0)) * 1e-15
        lx, hx, ly, hy = min(x0, x1, x2), max(x0, x1, x2), min(y0, y1, y2), max(y0, y1, y2); bx0 = max(np.ceil((lx - 2048) / 4096), 0.); bx1 = min(np.floor((hx - 2048) / 4096), vw - 1.); by0 = max(np.ceil((ly - 2048) / 4096), 0.); by1 = min(np.floor((hy - 2048) / 4096), vh - 1.)
        out[t] = 0 if bx0 > bx1 or by0 > by1 or (cull and d < -e) else 1 if abs(d) > e else 2
from tfilt import room, sub
def cut(x): r = x.astype(np.float32); return np.where(np.abs(r.astype(np.float64)) > np.abs(x), np.nextafter(r, np.float32(0)), r).astype(np.float64)
near = lambda x: x.astype(np.float32).astype(np.float64)
def corner(v, C, vp, how, rng):
    """window corners like the vertex program and the chip calculate them; how = rounding after every operation"""
    q = (lambda x: x) if how is None else how; s = q(v); p = q(q(s * C[392][3]) + C[392][:3]); e = np.zeros_like(p) + C[379][:3]
    for k in range(3): e = q(e + q(p[:, k:k + 1] * C[376 + k][:3]))
    c = np.zeros((len(v), 4)) + C[375]
    for k in range(3): c = q(c + q(e[:, k:k + 1] * C[372 + k]))
    with np.errstate(divide='ignore', invalid='ignore'): r = q(1 / c[:, 3])
    if rng is not None: r = q(r * (1 + rng.uniform(-1, 1, len(r)) * 2. ** -20))
    return q(q(q(c[:, 0] * r) * vp[4]) + vp[0]), q(q(q(c[:, 1] * r) * vp[5]) + vp[1]), c[:, 3]
def rot(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3))); q *= np.sign(np.diag(r)); return q if np.linalg.det(q) > 0 else -q
def batch(no, T):
    rng = np.random.default_rng(SEED * 1000 + no); f32a = lambda a: np.asarray(a, np.float32).astype(np.float64); zoom = float(np.exp(rng.uniform(np.log(.7), np.log(10)))) if no % 3 else 1.; vw, vh = (960, 720); vp = [480., 360., 0., 0., 480., -360., 1., 0.]; Rw = rot(rng) if no else np.array([[0, -1, 0], [0, 0, 1], [1, 0, 0.]]); C = {}; zn = 4. if no % 4 else 1.
    for k in range(3): C[372 + k] = f32a([1.17779 * zoom * Rw[0, k], 2.09384 * zoom * Rw[1, k], 0, Rw[2, k]])
    C[375] = f32a([0, -3.05176e-05, zn, 0]); prog = open(H + 'run/vpblock.bin', 'rb').read(); s = msim.Script(); s.M(VP, prog); s.M(FD + 0xca500, P32(0, 0, POOL, 0)); s.M(FD + 0xda268, P32(0x1000)); W = []; D = []
    A = lambda *w: W.extend(int(x) & 0xffffffff for x in w)
    A(0x40208, 0x9090148, 0x808c0, vw << 16, vh << 16, 0x200a20, *[F(x) for x in vp], 0x81738, 0, 0, 0x41830, 0x405, 0x41834, 0x900, VP - 0x30000000 | 2, 17 << 18 | 0x1efc, 372, *[F(x) for k in range(4) for x in C[372 + k]]); vb, ib = VB, IB; ND = 40
    for i in range(ND):
        nt = int(rng.integers(1, 40)) if i % 5 == 0 else int(rng.integers(2000, 12000)); fl = rng.random() < .3; cull = rng.random() < .75; dist = np.exp(rng.uniform(np.log(1.5), np.log(20000))); a, b = rng.uniform(-.9, .9, 2); mid = Rw.T @ (np.array([a / zoom, b / zoom * .6, 1]) * dist)
        sz = np.exp(rng.uniform(np.log(1), np.log(4000))); R = rot(rng) * np.exp(rng.uniform(-.7, .7)); Cd = dict(C); Cd[392] = f32a(np.append(rng.uniform(-1, 1, 3) * (sz if i % 2 else 5000), 1. if fl else sz / 32768)); t = mid - Cd[392][:3] @ R
        for k in range(3): Cd[376 + k] = f32a(np.append(R[k], 0))
        Cd[379] = f32a(np.append(t, 1)); sc = np.linalg.norm(R[0]); px = 480 * 1.17779 * zoom * sc / dist                    # pixels per unit of the model in the middle of the draw
        base = rng.uniform(-1, 1, (nt, 1, 3)) * (sz if fl else 32768) * rng.choice([1, .3, .05]); size = np.exp(rng.uniform(np.log(.02), np.log(300 if rng.random() < .5 else 6), (nt, 1, 1))) / px / (1 if fl else Cd[392][3]); off = rng.uniform(-1, 1, (nt, 3, 3)) * size
        thin = rng.random(nt) < .2; off[thin, 2] = off[thin, 1] * rng.uniform(.2, 1.5, (int(thin.sum()), 1)) + rng.normal(size=(int(thin.sum()), 3)) * size[thin, 0] * .01; v = base + off; v = f32a(v).reshape(-1, 3) if fl else np.clip(np.rint(v), -32768, 32767).reshape(-1, 3); nv = len(v); idx = np.arange(nv).reshape(-1, 3)
        if rng.random() < .3: idx = np.sort(rng.integers(0, 900, (nt, 1)) + np.arange(nt)[:, None] * 3 // 2 + rng.integers(0, 500, (nt, 3)), 1)[:, rng.permutation(3)] % nv       # shared corners like a mesh
        if rng.random() < .05: idx = idx[rng.permutation(nt)]                                              # far apart: every piece is too wide for the window
        vb = vb + 255 & ~127; vb += int(rng.integers(0, 8)) * (16 if fl else 8); d = np.zeros((nv, 4)); d[:, :3] = v; b_ = d.astype('>f4').tobytes() if fl else d.astype('>i2').tobytes(); s.M(vb, b_); ib = ib + 15 & ~15; ib += 2 * int(rng.integers(0, 64)); n = 3 * nt; s.M(ib, idx.astype('>u2').tobytes())
        A(17 << 18 | 0x1efc, 376, *[F(x) for k in range(4) for x in Cd[376 + k]]); A(5 << 18 | 0x1efc, 392, *[F(x) for x in Cd[392]]); A(0x4183c, int(cull), 0x41680, vb - 0x30000000 | 0x80000000, 0x41740, 0x11042 if fl else 0x10845)
        r = ((0 - ib) & 127) >> 1; r = 256 if not r or r >= n else r; w = []; f = 0
        while f < n: r = min(r, n - f); w.append((r - 1) << 24 | f); f += r; r = 256
        D.append((len(W), len(w), idx, v, Cd, cull, ib, fl)); A(0x41714, 0, 0x8181c, ib - 0x30000000, 0x11, 0x41808, 5, 0x40001824 | len(w) << 18, *w, 0x41808, 0); vb += len(b_); ib += 2 * n
    assert ib < 0x32400000 and vb < IB, (hex(ib), hex(vb)); blob = bytearray(open(H + 'filt/filt.bin', 'rb').read()); blob[28:32] = P32(1)
    for n_, v_ in (('S_pool', POOL), ('S_cap', 1000)): blob[SYM[n_] - BLOB:SYM[n_] - BLOB + 4] = P32(v_)                          # the limit per job would refuse most of these lists; it has its own tests (attack_models_b)
    s.L(BLOB, blob); s.L(0x3f80, bytes(48) + P32(FD) + b'\x1d' + bytes(75))
    W = np.array(W, '>u4'); P = []; o = OUT; st = 0; ends = [(a + 10 + n) for a, n, *_ in D] + [len(W)]; cuts = [0]                 # pieces of at most 4 KB, whole draws
    for e in ends:
        if e - cuts[-1] > 1000: cuts.append(st)
        st = e
    cuts.append(len(W)); cuts = sorted(set(cuts))
    for a, e in zip(cuts, cuts[1:]):
        d = W[a:e].tobytes(); assert len(d) <= 0x2000; s.L(LSC, d + bytes(-len(d) % 16)); s.L(0x3f000, P32(LSC, LSC + 0x2000, LSC + len(d), 0)); s.L(0x3f040, P32(0, OUT + 0x400000, o, 0)); s.R(0, 0x3fffc); s.R(1, 0x3e000, 0x3000); s.R(3, 0x3f000); s.R(4, 0x3f040); s.X(BLOB + 0x20); P.append((a, e, o)); o += len(d) + 15 & ~15
    s.D(OUT, o - OUT); s.D(POOL + 0x1000, 0x280000); s.D(FD + 0xda268, 16); s.d(0x3e000, 16); O, txt, rc = msim.run('filt', [('-', 0x30000000, 0x2400000, 0)], s, 'rnd'); assert rc == 0, txt[-800:]
    out, pool, cnt = O[-4][2], O[-3][2], struct.unpack('>I', O[-2][2][:4])[0]; N = np.concatenate([np.frombuffer(out, '>u4', e - a, p - OUT) for a, e, p in P]); T['cycles'] += sum(x[2][2] for x in O if x[0] == 'X'); assert cnt < 0x280000
    for a, nw, idx, v, Cd, cull, ib, fl in D:
        old, new = W[a:a + 10 + nw], N[a:a + 10 + nw]; T['draws'] += 1; T['triangles'] += len(idx)
        if (old == new).all(): k = np.ones(len(idx), bool); T['draws unchanged'] += 1
        elif not new.any(): k = np.zeros(len(idx), bool); T['draws empty'] += 1
        else:
            assert (new[:3] == old[:3]).all() and (new[4:7] == old[4:7]).all(); q = int(new[7]) >> 18 & 0x7ff; f = 0
            for x in new[8:8 + q]: assert int(x) & 0xffffff == f; f += (int(x) >> 24) + 1
            assert new[8 + q] == 0x41808 and not new[9 + q:].any() and q <= nw; ad = int(new[3]) + 0x30000000 - POOL - 0x1000; assert 0 <= ad and ad + 2 * f <= cnt - 0x1000; r = np.frombuffer(pool, '>u2', f, ad).astype(np.int64).reshape(-1, 3); k, bad = sub(idx.astype(np.int64), r); assert bad < 0
        rows = idx[~k]; T['left out'] += len(rows); X = {}; full = [corner(v, Cd, vp, h, g) for h, g in ((None, None), (near, None), (cut, None), (near, rng))]
        c379 = np.abs(Cd[379][:3]).max(); E = 2. ** -19 * (c379 + np.abs(Cd[392][:3]).sum() + (np.abs(v).sum(1) if fl else 98304) * abs(Cd[392][3])) * max(np.abs([Cd[k][3] for k in (372, 373, 374)]).sum(), 1); x, y, w = full[0]; K0 = max(480 * sum(abs(Cd[k][0]) for k in (372, 373, 374)), 360 * sum(abs(Cd[k][1]) for k in (372, 373, 374)))
        with np.errstate(divide='ignore', invalid='ignore'): tol = 1 / 64 + E * (K0 + np.abs(x - 480) + np.abs(y - 360)) / w
        ok = w > np.maximum(64 * E, 1.001 * zn + E) * 1.01
        for i in (1, 2, 3):
            u = ok & (np.abs(x) < 3e4) & (np.abs(y) < 3e4)
            if u.any(): T['max'] = max(T['max'], float((np.maximum(np.abs(full[i][0] - x), np.abs(full[i][1] - y)) / tol)[u].max()))
        see = []
        for x_, y_, w_ in full:
            q = np.zeros(len(idx), np.int64); z = (w_[idx] > zn).all(1); u = np.nonzero(z)[0]; r = np.zeros(len(u), np.int64)
            with np.errstate(invalid='ignore'): seen(np.floor(x_[idx[u]] * 4096 + .5), np.floor(y_[idx[u]] * 4096 + .5), cull, float(vw), float(vh), r)
            q[u] = r; q[~z] = 3; see.append(q)                                                       # 3 = in front of the near plane, the chip cuts it: must stay
        for i, q in enumerate(see):
            T['LOST'] += int(((q == 1) & ~k).sum()); T['not sure (area nearly 0)'] += int(((q == 2) & ~k).sum()); T['LOST near the eye'] += int(((q == 3) & ~k).sum())
        T['kept although nothing to see'] += int(((see[0] == 0) & k).sum()); T['kept'] += int(k.sum()); T['shows something'] += int((see[0] > 0).sum())
        if len(rows): r = np.zeros(len(rows)); why = np.zeros(len(rows), np.int64); room(x, y, rows.astype(np.int64), cull, float(vw), float(vh), r, why); T['min'] = min(T['min'], float((r / tol[rows].max(1)).min()))
if __name__ == '__main__':
    if not os.path.exists(H + 'run/vpblock.bin'):
        d = np.fromfile('@BO3@/build/wf2/attack_vp/progs.bin', '<u4'); import vpcheck
        raise SystemExit
    T = collections.defaultdict(float); T['min'] = 1e9; t0 = time.time()
    for b in range(NB): batch(b, T); print('batch %d, %.0f s, %d triangles, left out %d, LOST %d' % (b, time.time() - t0, T['triangles'], T['left out'], T['LOST']))
    for k, v in T.items(): print('%14.6g  %s' % (v, k))
