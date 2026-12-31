"""tfilt.py rec [step ..] [patch=file] [min=n] [prof]: runs the machine code of filt.c on the command lists of a recorded picture, cut into parts like the game's job sends them.
Checks every changed draw: the new list = the old one without some triangles, same order; every triangle that was left out stays invisible even when each corner moves by the tolerance (double precision).
patch=file writes the changes for models/sim (-patch file)."""
from lists import *; import msim as simlib, numba as nb, pickle
from msim import P32
FD = 0x01000000; OUT = 0x02000000; BLOB = 0x27000; C0 = 0x190000; LSC = 0x20000; OTHER = 0x3422080 - FD; LIST = {11: 30, 12: 29, 14: 13, 15: 2, 16: 1, 17: 0, 18: 7, 19: 8}
def job(st): b = bytearray(128); b[48:52] = P32(FD); k = LIST[st]; b[60 if k >= 29 else 67] = k; return bytes(b)          # block of the job: picture block and number of the list, at the places of the game
def before(s, used=C0, note=0): s.M(OTHER + 0xca500, P32(0, 0, 0x24e1000 - 0x36f000, 0)); s.M(OTHER + 0xda260, P32(0, 0, used, 0)); s.M(0x24e1000, bytes(116) + P32(note) + bytes(8))          # what the filter reads of the picture before: command memory used, pieces taken by our lists
OREG = ('-', OTHER + 0xca500 & ~0xffff, 0x20000, 0)
@nb.njit(cache=True)
def room(X, Y, T, cull, vw, vh, out, why):
    """largest movement of the corners (pixels) for which triangle T stays invisible; X, Y = window corners (pixel centres at whole numbers + 0.5)"""
    for t in range(T.shape[0]):
        a, b, c = T[t]; x0, x1, x2, y0, y1, y2 = X[a], X[b], X[c], Y[a], Y[b], Y[c]; lx, hx, ly, hy = min(x0, x1, x2), max(x0, x1, x2), min(y0, y1, y2), max(y0, y1, y2); best = -1e9; k = 0
        for v, n in ((.5 - hx, 2), (lx - vw + .5, 2), (.5 - hy, 2), (ly - vh + .5, 2)):
            if v > best: best = v; k = n
        for l, h in ((lx, hx), (ly, hy)):
            f = np.floor(l - .5) + 1.5; v = min(f - h, l - (f - 1))                      # next centre above l; none may lie in [l, h]
            if v > best: best = v; k = 4
        if cull:
            d = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0); p = 2 * ((hx - lx) + (hy - ly))
            if d <= 0:
                v = (-p + np.sqrt(p * p - 32 * d)) / 16
                if v > best: best = v; k = 1
        out[t] = best; why[t] = k
@nb.njit(cache=True)
def sub(old, new):
    """places of the triangles of new in old (order kept), -1 = not found; returns kept flags"""
    k = np.zeros(old.shape[0], np.bool_); j = 0
    for i in range(new.shape[0]):
        while j < old.shape[0] and not (old[j, 0] == new[i, 0] and old[j, 1] == new[i, 1] and old[j, 2] == new[i, 2]): j += 1
        if j == old.shape[0]: return k, i
        k[j] = True; j += 1
    return k, -1
def runlists(rec, steps, prog='filt', head=None, prof=None, room_=4096):
    m, R, g = lists(rec); base = min(L['head'] for L in R); blob = bytearray(open('@BO3@/build/wf2/models/v2/filt/filt.bin', 'rb').read())
    for i, v in (head or {}).items(): blob[4 * i:4 * i + 4] = P32(v)
    blob[28:32] = P32(1)                    # the whole program is there at once (in the game the first call loads the second part)
    s = simlib.Script(); s.M(FD + 0xca500, P32(0, 0, base, 0)); s.M(FD + 0xda268, P32(C0)); before(s); J = []; o = OUT
    for st in steps:
        L = max(R, key=lambda L: L['steps'].get(st, 0)); s.L(BLOB, blob); s.L(0x3f80, job(st)); H = []
        for a, n in chunks(m, L, room_):
            d = m.arr(a, n, np.uint8).tobytes(); s.L(LSC, d + bytes(-n % 16)); s.L(0x3f000, P32(LSC, LSC + 0x1000, LSC + n, 0)); s.L(0x3f040, P32(0, OUT + 0x400000, o, 0)); s.R(0, 0x3fffc); s.R(1, 0x3e000, 0x3000); s.R(3, 0x3f000); s.R(4, 0x3f040); s.X(BLOB + 0x20, (st, a, n)); s.d(0x3f040, 16, 'B'); H.append((a, n, o)); o += n + 15 & ~15
        J.append((st, L, H)); s.d(BLOB, 0x14000, 'ls%d' % st)
    s.D(OUT, o - OUT, 'cmd'); s.D(FD + 0xda268, 16, 'cnt'); s.D(base + C0, 0x100000, 'pool')
    F = '@BO3@/logs/snap/%s/frame.cmd' % rec; regs = [(F, r[0], r[1], r[3]) for r in m.R if r[2] is m.R[0][2]] + [('-', FD, 0x100000, 0), ('-', OUT, 0x400000, 0), OREG]
    O, txt, rc = simlib.run(prog, regs, s, 't_' + rec, dict(PROF=prof) if prof else {}); print(txt[-1500:], 'rc', rc); return m, base, J, O
def nm(a): return a
if __name__ == '__main__':
    A = sys.argv[1:]; rec = A[0]; ST = [int(x) for x in A[1:] if x.isdigit()] or [12, 16, 19]; opt = dict(x.split('=') for x in A[1:] if '=' in x); hd = {2: int(opt['min'])} if 'min' in opt else {}
    m, base, J, O = runlists(rec, ST, head=hd, prof='prof_%s.txt' % rec if 'prof' in A else None); X = [o for o in O if o[0] == 'X']; get = {o[1]: o[2] for o in O if o[0] != 'X'}
    cmd = np.frombuffer(get['cmd'], '>u4'); pool = get['pool']; used = struct.unpack('>I', get['cnt'][:4])[0] - C0; print('command memory used: %x' % used); PA = []; al = {d.addr: d for d in sm.draws(sm.M(rec), tuple(ST)) if not isinstance(d, tuple) and d.prim == 5}
    for st, L, H in J:
        tot = collections.Counter(); cy = [x for x in X if x[1][0] == st]; worst = 1e9; wt = None; whyc = collections.Counter(); mv = []
        for a, n, o in H:
            old = m.arr(a, n // 4, '>u4'); new = cmd[(o - OUT) // 4:(o - OUT) // 4 + n // 4]; i = 0
            while i < len(old):
                w = int(old[i])
                if w == 0x41714 and i + 8 < len(old) and old[i + 2] == 0x8181c and old[i + 5] == 0x41808 and int(old[i + 7]) & 0x1ffc == 0x1824:
                    nw = int(old[i + 7]) >> 18 & 0x7ff; e = i + 10 + nw; tot['draws'] += 1; d = al[a + 4 * (i + 5)]; q = sm.indices(d); tot['tri'] += len(q) // 3 if q is not None else 0; tot['words'] += nw
                    if (old[i:e] == new[i:e]).all(): tot['same'] += 1; tot['left'] += len(q) // 3 if q is not None else 0; i = e; continue
                    PA.append((a + 4 * i, new[i:e].tobytes())); q = q.astype(np.int64).reshape(-1, 3)
                    if not new[i:e].any(): k = np.zeros(len(q), bool); tot['empty'] += 1
                    else:
                        assert (new[i:i + 3] == old[i:i + 3]).all() and new[i + 4] == 0x11 and (new[i + 5:i + 7] == old[i + 5:i + 7]).all(); w7 = int(new[i + 7]); k_ = w7 >> 18 & 0x7ff; assert w7 & ~(0x7ff << 18) == 0x40001824 and k_ <= nw; f = 0
                        for x in new[i + 8:i + 8 + k_]: assert int(x) & 0xffffff == f; f += (int(x) >> 24) + 1
                        assert new[i + 8 + k_] == 0x41808 and not new[i + 9 + k_:e].any(); ad = int(new[i + 3]) + 0x30000000; assert base + C0 <= ad and ad + 2 * f <= base + C0 + used, hex(ad); z = np.frombuffer(pool, '>u2', f, ad - base - C0).astype(np.int64).reshape(-1, 3); k, bad = sub(q, z); assert bad < 0, (d.no, bad, len(z), len(q)); tot['left'] += len(z)
                    out = q[~k]; u, inv = np.unique(q, return_inverse=True); inv = inv.reshape(-1, 3); C = cf(d); v = sm.attr(d, 0, u)[:, :3].astype(np.float64); p = v * C[392, 3] + C[392, :3]; W = p @ C[376:379, :3] + C[379, :3]; P = W @ C[372:375] + C[375]; g = d.G; w_ = P[:, 3]; T = np.abs(C[379, :3]).max(); P1 = np.abs(C[392, :3]).sum() + (98304. if g[0x1740] & 15 == 5 else np.abs(v).sum(1)) * abs(C[392, 3])
                    with np.errstate(divide='ignore', invalid='ignore'): x_ = P[:, 0] / w_ * f32(g[0xa30]); y_ = P[:, 1] / w_ * f32(g[0xa34]); tol = 1 / 64 + 2. ** -19 * (P1 + T) * (754 + abs(x_) + abs(y_)) / w_
                    t = inv[~k]; assert (w_[t] > 0).all(), ('behind the eye', st, d.no); r = np.zeros(len(t)); why = np.zeros(len(t), np.int64); cu = g.get(0x183c) == 1 and g.get(0x1830) == 0x405; room(x_ + f32(g[0xa20]), y_ + f32(g[0xa24]), t.astype(np.int64), cu, float(g[0x8c0] >> 16), float(g[0x8c4] >> 16), r, why)
                    q_ = r / tol[t].max(1); whyc.update(why.tolist())
                    if len(q_): mv.append(q_.min())
                    if len(q_) and q_.min() < .98:
                        jj = np.nonzero(~k)[0][q_ < .98]; tot['WRONG'] += len(jj); tot['WRONGdraws'] += 1; print('   WRONG: step %d draw %d (%d triangles, corners %d..%d, format %x): %d triangles, first %s' % (st, d.no, len(q), u[0], u[-1], g[0x1740], len(jj), [(int(x), q[x].tolist(), round(float(r[np.nonzero(np.nonzero(~k)[0] == x)[0][0]]), 3)) for x in jj[:6]]))
                    if len(q_) and q_.min() < worst: worst = q_.min(); j = int(q_.argmin()); wt = (d.no, q[~k][j].tolist(), r[j], tol[t].max(1)[j], x_[t[j]].tolist(), y_[t[j]].tolist(), w_[t[j]].tolist())
                    i = e; continue
                assert (old[i] == new[i]), (hex(a + 4 * i)); 
                i += 1 if w == 0 or w & 0xa0030003 else 1 + (w >> 18 & 0x7ff)
        c = sum(x[2][2] for x in cy); print('%s step %d: %d parts, %d draws (%d unchanged, %d empty), triangles %d -> %d, %.3f ms SPE (%.1f cycles per triangle), %d transfers, %d KB; dual/branch: %d instructions, %d missed' % (rec, st, len(H), tot['draws'], tot['same'], tot['empty'], tot['tri'], tot['left'], c / 3.192e6, c / max(tot['tri'], 1), sum(x[2][6] for x in cy), sum(x[2][7] for x in cy) >> 10, sum(x[2][3] for x in cy), sum(x[2][5] for x in cy)))
        print('   left out by: %s; smallest free movement / tolerance: %.4f %s' % (dict(whyc), worst, wt)); ls = get['ls%d' % st]
    if 'patch' in opt:
        with open(opt['patch'], 'wb') as f:
            f.write(P32(0, base + C0, used) + pool[:used])
            for a, b in PA: f.write(P32(1, a, len(b)) + b)
        print('patch:', len(PA), 'draws', os.path.getsize(opt['patch']) if 0 else '')
    if 'state' in A:
        SY = {l.split()[2]: int(l.split()[0], 16) for l in open('@BO3@/build/wf2/models/v2/filt/filt.sym') if len(l.split()) == 3}
        for st, L, H in J:
            ls = get['ls%d' % st]; w = lambda a, n=1: struct.unpack_from('>%dI' % n, ls, a - BLOB); print(st, 'st', w(SY['st'], 16)); print('  ', ' '.join('%s=%x' % (k, w(a)[0]) for k, a in SY.items() if k.startswith('S_'))); print('   pg', [('%x' % x, y) for x, y in zip(w(SY['pg'], 64)[::2], w(SY['pg'], 64)[1::2]) if x])
