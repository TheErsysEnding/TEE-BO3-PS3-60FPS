"""pix.py [seed] [runs] [job=s2new] [tab=new] [bad=...] : the job fx_draw_sprite_geo of the game against the new one, compared at the level of PIXELS.
Both programs run in the emulator on the real lists of two memory copies, but in every run all elements get the flipbook bytes and the table of ONE element of the map (random), and the camera stands at a random place with a random direction and angle
(normal, zoomed, upper / lower half, side by side, 4:3).  Then every sprite is drawn twice in Python (own code: homogeneous triangles, picture levels, two readings for slanted pictures, own decoder) with the corners of the game and with the new ones:
  lost = pixels of the game whose alpha (the larger one of the two pictures) times the alpha of the sprite is at least 1/2 of 1/255 and that the new corners do not cover,
  other = pixels covered by both whose alpha differs by more than half a step / one step,  more = pixels covered only by the new corners.
bad= deliberate mistakes: margin (factor / 4), swap (left and right exchanged), far (every cut 6/128 further), level (brightness level one too dark)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('BUILD', 'bo3zm19s')
import sys, struct, random, pickle, subprocess, time, collections
A = sys.argv[1:]; OPT = dict(a.split('=') for a in A if '=' in a); P_ = [a for a in A if '=' not in a]; seed = int(P_[0]) if P_ else 1; RUNS = int(P_[1]) if len(P_) > 1 else 60; JOB = OPT.get('job', 's2new'); TAB = OPT.get('tab', 'new'); BAD = OPT.get('bad', ''); FORM = int(OPT.get('form', '2')); sys.argv = ['x', 'new', 'fire']
import numpy as np, numba as nb
from tabchk import Snap, Mem, elements, pictures, record, levels, H
SN = OPT.get('snap', 'fire'); PAR = {'fire': ['16b0890 16b0ab0 16ac790 36cfaf80 b70cf 16b4890', '16b0ac0 16b0b60 16ac790 36cfaf80 b70cf 16b4890'], 'r20': ['16b0890 16b09b0 16ac790 36cfaf80 88f4d 16b4890']}[SN]; CAM = 0x36cfaf80
rnd = random.Random(seed); S = Snap(SN if SN == 'fire' else 'r20'); C = Mem('frame3'); EL = {e: ms for e, nm, j, ms in elements(S)}
@nb.njit(cache=True)
def samp(T, off, lw, lh, mips, s, t, lod):
    if lod <= 0: k0 = 0; fr = 0.0
    else:
        if lod > mips - 1: lod = mips - 1.0
        q = np.floor(lod * 256 + .5) / 256; k0 = int(q); fr = q - k0
    r = 0.0
    for z in range(2):
        k = k0 + z
        if z and (fr <= 0 or k >= mips): break
        w, h = lw[k], lh[k]; a = np.floor(s * w * 256) - 128; b = np.floor(t * h * 256) - 128; xi = int(np.floor(a / 256)); yi = int(np.floor(b / 256)); fx = a / 256 - xi; fy = b / 256 - yi; x0 = xi % w; x1 = (xi + 1) % w; y0 = yi % h; y1 = (yi + 1) % h; o = off[k]
        p = T[o + y0 * w + x0] * (1 - fx) + T[o + y0 * w + x1] * fx; q2 = T[o + y1 * w + x0] * (1 - fx) + T[o + y1 * w + x1] * fx; v = p + (q2 - p) * fy
        r = v if z == 0 else r + (v - r) * fr
    return r
@nb.njit(cache=True)
def tex(T, off, lw, lh, mips, s0, t0, sx, tx, sy, ty, s, t):
    """s0.. = coordinates at the 2x2 block's first pixel, right of it, below it; s, t = this pixel"""
    w, h = lw[0], lh[0]; dxs = sx - s0; dxt = tx - t0; dys = sy - s0; dyt = ty - t0; ax = dxs * w; ay = dxt * h; bx = dys * w; by = dyt * h; pa = ax * ax + ay * ay; pb = bx * bx + by * by; det = abs(ax * by - ay * bx); su = pa + pb; q = su * su * .25 - det * det; q = np.sqrt(q) if q > 0 else 0.0
    mx = su * .5 + q; mn = max(su * .5 - q, 0.0); n = 1
    if mx > 1e-12:
        ra = min(np.sqrt(mx / max(mn, 1e-12)), 2.0); n = max(int(np.ceil(ra - 1e-3)), 1)
        if mx <= 1: n = 1
        lod = .5 * np.log2(max(mx / (ra * ra), 1e-20))
    else: lod = .5 * np.log2(1e-20)
    lod += .25
    if n == 1: return samp(T, off, lw, lh, mips, s, t, lod)
    if pa > pb: gx, gy = dxs, dxt
    else: gx, gy = dys, dyt
    return .5 * (samp(T, off, lw, lh, mips, s - .25 * gx, t - .25 * gy, lod) + samp(T, off, lw, lh, mips, s + .25 * gx, t + .25 * gy, lod))
@nb.njit(cache=True)
def tri(Pc, uv, i0, i1, i2, M):
    """homogeneous triangle: rows 0..2 edge functions, 3..6 the four coordinates / w, 7 = 1 / w; False = no area"""
    a = np.empty((3, 3))
    for j, i in enumerate((i0, i1, i2)):
        for k in range(3): a[k, j] = Pc[i, k]
    d = a[0, 0] * (a[1, 1] * a[2, 2] - a[1, 2] * a[2, 1]) - a[0, 1] * (a[1, 0] * a[2, 2] - a[1, 2] * a[2, 0]) + a[0, 2] * (a[1, 0] * a[2, 1] - a[1, 1] * a[2, 0])
    if abs(d) < 1e-14: return False
    M[0, 0] = (a[1, 1] * a[2, 2] - a[1, 2] * a[2, 1]) / d; M[0, 1] = (a[0, 2] * a[2, 1] - a[0, 1] * a[2, 2]) / d; M[0, 2] = (a[0, 1] * a[1, 2] - a[0, 2] * a[1, 1]) / d
    M[1, 0] = (a[1, 2] * a[2, 0] - a[1, 0] * a[2, 2]) / d; M[1, 1] = (a[0, 0] * a[2, 2] - a[0, 2] * a[2, 0]) / d; M[1, 2] = (a[0, 2] * a[1, 0] - a[0, 0] * a[1, 2]) / d
    M[2, 0] = (a[1, 0] * a[2, 1] - a[1, 1] * a[2, 0]) / d; M[2, 1] = (a[0, 1] * a[2, 0] - a[0, 0] * a[2, 1]) / d; M[2, 2] = (a[0, 0] * a[1, 1] - a[0, 1] * a[1, 0]) / d
    for k in range(3):
        M[7, k] = M[0, k] + M[1, k] + M[2, k]
        for c in range(4): M[3 + c, k] = uv[i0, c] * M[0, k] + uv[i1, c] * M[1, k] + uv[i2, c] * M[2, k]
    return True
@nb.njit(cache=True)
def edge(M, ok, x, y):
    """distance of the pixel's centre to the outline of the two triangles, in pixels (roughly)"""
    fx = x + .5; fy = y + .5; r = 1e9
    for z in range(2):
        if not ok[z]: continue
        for k in range(3):
            if z == 0 and k == 1 or z == 1 and k == 1: continue          # the common diagonal
            m = M[z][k]; d = abs(m[0] * fx + m[1] * fy + m[2]) / max(np.sqrt(m[0] * m[0] + m[1] * m[1]), 1e-30)
            if d < r: r = d
    return r
@nb.njit(cache=True)
def value(M, ok, x, y, T, off, lw, lh, mips, out):
    """alpha of both pictures at the pixel (x, y); False = not covered.  M: two triangles"""
    fx = x + .5; fy = y + .5
    for z in range(2):
        if not ok[z]: continue
        m = M[z]; a = m[0, 0] * fx + m[0, 1] * fy + m[0, 2]; b = m[1, 0] * fx + m[1, 1] * fy + m[1, 2]; c = m[2, 0] * fx + m[2, 1] * fy + m[2, 2]
        if a < 0 or b < 0 or c < 0 or a + b + c <= 0: continue
        x0 = (x & ~1) + .5; y0 = (y & ~1) + .5
        for p in range(2):
            u, v = m[3 + 2 * p], m[4 + 2 * p]; w = m[7]
            w0 = w[0] * x0 + w[1] * y0 + w[2]; w1 = w0 + w[0]; w2 = w0 + w[1]; w3 = w[0] * fx + w[1] * fy + w[2]
            s0 = (u[0] * x0 + u[1] * y0 + u[2]) / w0; t0 = (v[0] * x0 + v[1] * y0 + v[2]) / w0; sx = (u[0] * (x0 + 1) + u[1] * y0 + u[2]) / w1; tx = (v[0] * (x0 + 1) + v[1] * y0 + v[2]) / w1; sy = (u[0] * x0 + u[1] * (y0 + 1) + u[2]) / w2; ty = (v[0] * x0 + v[1] * (y0 + 1) + v[2]) / w2
            out[p] = tex(T, off, lw, lh, mips, s0, t0, sx, tx, sy, ty, (u[0] * fx + u[1] * fy + u[2]) / w3, (v[0] * fx + v[1] * fy + v[2]) / w3)
        return True
    return False
@nb.njit(cache=True)
def compare(Po, uo, Pn, un, al, W, H_, T, off, lw, lh, mips, cap, ph, st, tol):
    """st: 0 pixels looked at, 1 lost, 2 largest lost alpha, 3 covered by both, 4 other by > .5, 5 by > 1, 6 largest difference, 7 more, 8 largest more, 9 pixels exactly on the outline (nearer than the rounding of the corners: 0.0015 units at places around 5000) that came or went"""
    Mo = np.zeros((2, 8, 3)); Mn = np.zeros((2, 8, 3)); oo = np.zeros(2, np.bool_); on = np.zeros(2, np.bool_); a = np.zeros(2); b = np.zeros(2)
    oo[0] = tri(Po, uo, 0, 1, 2, Mo[0]); oo[1] = tri(Po, uo, 2, 3, 0, Mo[1]); on[0] = tri(Pn, un, 0, 1, 2, Mn[0]); on[1] = tri(Pn, un, 2, 3, 0, Mn[1])
    x0, x1, y0, y1 = 0, W, 0, H_
    if min(Po[0, 2], Po[1, 2], Po[2, 2], Po[3, 2]) > .01:
        X = Po[:, 0] / Po[:, 2]; Y = Po[:, 1] / Po[:, 2]; x0 = max(0, int(max(min(X.min(), 1e6), -1e6)) - 1); x1 = min(W, int(max(min(X.max(), 1e6), -1e6)) + 2); y0 = max(0, int(max(min(Y.min(), 1e6), -1e6)) - 1); y1 = min(H_, int(max(min(Y.max(), 1e6), -1e6)) + 2)
    if x1 <= x0 or y1 <= y0: return
    n = (x1 - x0) * (y1 - y0); step = max(1, n // cap); y = y0 + ph % step if step < y1 - y0 else y0 + ph % (y1 - y0)
    while y < y1:
        for x in range(x0, x1):
            co = value(Mo, oo, x, y, T, off, lw, lh, mips, a); cn = value(Mn, on, x, y, T, off, lw, lh, mips, b)
            if not co and not cn: continue
            st[0] += 1
            if co and not cn:
                v = max(a[0], a[1]) * al
                if v >= .5 and edge(Mo, oo, x, y) < tol: st[9] += 1; continue
                if v >= .5: st[1] += 1
                if v > st[2]: st[2] = v
            elif cn and not co:
                v = max(b[0], b[1]) * al
                if v >= .5 and edge(Mo, oo, x, y) < tol: st[9] += 1; continue
                if v >= .5: st[7] += 1
                if v > st[8]: st[8] = v
            else:
                v = max(abs(a[0] - b[0]), abs(a[1] - b[1])) * al; st[3] += 1; st[4] += v > .5; st[5] += v > 1
                if v > st[6]: st[6] = v
        y += step
def half(h):
    s = np.where(h >> 15, -1., 1.); e = (h >> 10 & 31).astype(int); f = h & 1023; return s * np.where(e == 0, f * 2. ** -24, (1 + f / 1024) * 2. ** (e - 15.))
def camera(O, F, L, U, tx, ty):
    sx, cx = tx / np.sqrt(1 + tx * tx), 1 / np.sqrt(1 + tx * tx); sy, cy = ty / np.sqrt(1 + ty * ty), 1 / np.sqrt(1 + ty * ty); b = bytearray(S.rd(CAM, 0x170)); pf = lambda o, *v: struct.pack_into('>%df' % len(v), b, o, *map(float, v))
    pf(0, *O)
    for i, n in enumerate((F, sx * F + cx * L, sx * F - cx * L, sy * F + cy * U, sy * F - cy * U)): pf(16 + 16 * i, *n, n @ O)
    pf(0x70, *F, *L, *U); pf(0xa0, 1 / tx); pf(0xb4, 1 / ty)
    for i in range(3): pf(0x120 + 16 * i, -L[i], U[i], F[i], 0)
    pf(0x150, L @ O, -(U @ O), -(F @ O), 1); pf(0x160, tx, ty); return bytes(b)
def runs_of(f):
    b = open(f, 'rb').read(); i = 0; R = []
    while i < len(b):
        a, n = struct.unpack_from('>2I', b, i); i += 8
        if a == 0xffffffff: R.append([]); continue
        if n == 160: R[-1].append((a, b[i:i + 160]))
        i += n
    return R
if __name__ == '__main__':
    t0 = time.time(); tab = pickle.load(open(H + 'x/%s_%s_fire.pkl' % ('tab2' if FORM == 2 else 'tab', TAB), 'rb'))[0]; use = set()
    for l in open(H + 'x/dma_fire.txt'):
        q = l.split(); a, n = int(q[5], 16), int(q[7], 16)
        if 0x30000000 <= a < 0x40000000: use.add((a, n))
    EU = sorted(e for e in EL if any(a < e + 0x21c and e < a + n for a, n in use)); DON = [e for e, ms in EL.items() if e in tab and len(ms) == 1 and S.ok(pictures(S, ms[0])[0], 56)]; G = {}
    for e in DON: G.setdefault((pictures(S, EL[e][0])[0], S.rd(e + 0xc0, 2)), []).append(e)
    if 'only' in OPT: G = {k: v for k, v in G.items() if any(z in S.cs(S.u32(k[0]), 60) for z in OPT['only'].split(','))}
    G = sorted(G.items()); print('elements in use %d, elements to take tables from %d with %d pictures / grids' % (len(EU), len(DON), len(G)))
    base = runs_of(H + 'x/oA.out') if 0 else None; b = open(H + 'x/oA.out', 'rb').read(); i = 0; CT = []
    while i < len(b):
        a, n = struct.unpack_from('>2I', b, i); i += 8
        if n == 160: CT.append(np.mean([struct.unpack_from('>3f', b, i + 40 * j) for j in range(4)], 0))
        i += n
    L = open(H + 'x/pix_%d.lst' % seed, 'wb'); V = []
    for r in range(RUNS):
        (im, gr), es = G[rnd.randrange(len(G))]; d = rnd.choice(es); t = bytearray(struct.pack('>I', tab[d][1]) + b''.join(bytes(x) for x in tab[d][0]) + struct.pack('>2I', *tab[d][2:4]))
        if BAD == 'margin': struct.pack_into('>I', t, 0, struct.unpack_from('>I', t)[0] - 0x01000000)
        if BAD == 'swap':
            for k in range(8): t[4 + 4 * k], t[5 + 4 * k] = t[5 + 4 * k], t[4 + 4 * k]
        if BAD == 'far':
            for k in range(8): t[4 + 4 * k:8 + 4 * k] = bytes(min(63, x + 6) for x in t[4 + 4 * k:8 + 4 * k])
        if BAD == 'level' and FORM == 2: t[4:36] = t[8:36] + t[32:36]
        c = CT[rnd.randrange(len(CT))]; yaw, pit, rol = rnd.uniform(-3.15, 3.15), rnd.gauss(0, .5), rnd.gauss(0, .1) if rnd.random() < .3 else 0; cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pit), np.sin(pit); F = np.array([cy * cp, sy * cp, -sp]); L0 = np.array([-sy, cy, 0]); U0 = np.cross(F, L0); cr, sr = np.cos(rol), np.sin(rol); Lf, Up = cr * L0 + sr * U0, cr * U0 - sr * L0
        kind = rnd.choice(['normal', 'normal', 'zoom', 'upper half', 'upper half b', 'side', 'side b', '4:3']); tx, ty, W, Hh = {'normal': (.84905, .47759, 960, 720), 'zoom': (.84905, .47759, 960, 720), 'upper half': (1.69809, .47759, 960, 360), 'upper half b': (.84905, .238795, 960, 360), 'side': (.424523, .47759, 480, 720), 'side b': (.84905, .95518, 480, 720), '4:3': (.636787, .47759, 768, 720)}[kind]
        if kind == 'zoom': z = rnd.uniform(.12, 1); tx *= z; ty *= z
        ds = np.exp(rnd.uniform(np.log(12), np.log(2500))) * .85 / tx; O = c - F * ds + Lf * ds * tx * rnd.uniform(-.8, .8) + Up * ds * ty * rnd.uniform(-.8, .8); O = O.astype(np.float32).astype(float); cb = camera(O, F, Lf, Up, tx, ty)
        for a, x in ((CAM, cb), (CAM + 0x170, cb)): L.write(struct.pack('>3I', 1, a, len(x)) + x)
        fb = S.rd(d + 0xbc, 12)
        for e in EU: L.write(struct.pack('>3I', 1, e + 0xbc, 12) + fb + struct.pack('>3I', 1, e + 0xe4, 44) + bytes(t))
        hard = rnd.random() < .6                                     # without a soft edge: then turned sprites are cut too
        for e in EU: L.write(struct.pack('>3I', 1, e + 0x1f0, 4) + (bytes(4) if hard else S.rd(e + 0x1f0, 4)))
        w = [int(x, 16) for x in rnd.choice(PAR).split()]; L.write(struct.pack('>9I', 2, *(w + [0] * (8 - len(w))))); V.append((im, d, O, F, Lf, Up, tx, ty, W, Hh, kind))
    L.close(); W_ = '@BO3_WSL@/build/wf2/attack_sprite/x/'
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_sprite/job/run && for j in spold %s; do /tmp/atksprite/job/${j}_loop @BO3_WSL@/logs/snap/%s/mem.bin %spix_%d_$j.out %spix_%d.lst; done' % (JOB, SN, W_, seed, W_, seed)], stdin=subprocess.DEVNULL, capture_output=True, text=True); print(r.stdout.strip().replace('\n', ' | '), r.stderr[:300])
    RO = runs_of(H + 'x/pix_%d_spold.out' % seed); RN = runs_of(H + 'x/pix_%d_%s.out' % (seed, JOB)); [os.remove(H + 'x/pix_%d%s' % (seed, z)) for z in ('_spold.out', '_%s.out' % JOB, '.lst')]; assert len(RO) == len(RN) == RUNS, (len(RO), len(RN)); TX = {}; tot = np.zeros(10); K = collections.Counter(); worst = []; per = {}
    for (im, d, O, F, Lf, Up, tx, ty, W, Hh, kind), ro, rn in zip(V, RO, RN):
        assert [a for a, _ in ro] == [a for a, _ in rn], 'other places'
        if im not in TX:
            off, f, wh = record(S, im); q = levels(C, off, wh >> 16, wh & 0xffff, f >> 8 & 255 == 0x88, f >> 16 & 255); o = np.cumsum([0] + [x.size for x in q])[:-1]; TX[im] = (np.concatenate([x.ravel() for x in q]).astype(np.float32) / 35, o.astype(np.int64), np.array([x.shape[1] for x in q]), np.array([x.shape[0] for x in q]), len(q))
        for (a, x), (_, y) in zip(ro, rn):
            K['sprites'] += 1
            if x == y: K['the same bytes'] += 1; continue
            X, Y = (np.frombuffer(q, '>u4').reshape(4, 10) for q in (x, y)); same = [0, 0, 0, 0]
            if (X[:, [3, 4, 7, 8, 9]] != Y[:, [3, 4, 7, 8, 9]]).any(): K['OTHER WORDS THAN PLACE AND COORDINATE'] += 1
            c = []
            for q in (x, y):
                P = np.frombuffer(q, '>f4').reshape(4, 10)[:, :3].astype(float) - O; w = P @ F; c.append((np.stack([W / 2 * w - W / 2 / tx * (P @ Lf), Hh / 2 * w - Hh / 2 / ty * (P @ Up), w], -1), half(np.frombuffer(q, '>u2').reshape(4, 20)[:, 10:14].astype(np.int64))))
            st = np.zeros(10); compare(c[0][0], c[0][1], c[1][0], c[1][1], (X[0, 4] & 255) / 255, W, Hh, *TX[im], 20000, rnd.randrange(1 << 20), st, .001 + .0015 * W / 2 / tx / max(min(c[0][0][:, 2].min(), c[1][0][:, 2].min()), .5)); K['cut'] += 1; K['cut, soft edge' if X[0, 9] >> 8 & 255 else 'cut, no soft edge'] += 1
            if st[0]: K['cut and on the screen'] += 1
            tot[[0, 1, 3, 4, 5, 7, 9]] += st[[0, 1, 3, 4, 5, 7, 9]]; tot[[2, 6, 8]] = np.maximum(tot[[2, 6, 8]], st[[2, 6, 8]]); k = per.setdefault(kind, np.zeros(10)); k[[0, 1, 3, 4, 5, 7, 9]] += st[[0, 1, 3, 4, 5, 7, 9]]; k[[2, 6, 8]] = np.maximum(k[[2, 6, 8]], st[[2, 6, 8]])
            if st[1] or st[5] or st[7]: worst.append((max(st[2], st[6], st[8]), kind, S.cs(S.u32(im), 60), hex(d), int(st[1]), round(st[2], 1), int(st[5]), round(st[6], 1), int(st[7]), round(st[8], 1), 'alpha', int(X[0, 4] & 255)))
    print(JOB, TAB, BAD, 'seed', seed, dict(K)); f = lambda t: 'pixels %d, LOST %d (largest %.2f of 255), other by > .5: %d, > 1: %d (largest %.2f), more %d (%.2f), on the outline %d' % (t[0], t[1], t[2], t[4], t[5], t[6], t[7], t[8], t[9]); print('  ', f(tot)); [print('      %-13s' % k, f(v)) for k, v in sorted(per.items())]; worst.sort(key=lambda q: -q[0]); [print('      ', *q) for q in worst[:6]]; print('%.0f s' % (time.time() - t0))
