"""proto.py record [minpixels] : builds the changed list 19 (big thin sprites as meshes) and runs the simulator on it; compares the pictures after step 36 and the work of the chip.
The own data lies in the free part of the command memory of the recording (POOL + 200000)."""
import sys, os, json, subprocess, time; from job import *; from list19 import draws; import vpx
import job
if 'g64' in sys.argv: job.GMAX = 64
rec = sys.argv[1]; MINP = float(sys.argv[2]) if len(sys.argv) > 2 else 2500; OPT = set(sys.argv[3:]); m = Mem(rec); H = heads(m, POOL[rec], USED[rec]); G_ = json.load(open('grids.json')); TEX = {}
OWN = POOL[rec] + 0x200000; SLOT = 400; CB = 256                         # own memory, first program slot, first constant
class Out:
    def __init__(s, a): s.a = a; s.w = []
    def pos(s): return s.a + 4 * len(s.w)
    def cmd(s, me, *v): s.w += [len(v) << 18 | me] + list(v)
D = Out(OWN); IDX = []; JUMPS = {}; ST = collections.Counter(); INFO = []; progs = {}
IBASE = OWN + 0x60000; GRID = OWN + 0x5e000                              # index numbers; table of the 33 x 33 points
def header(off, s18, fmt):
    k = '%x' % off
    if k not in G_: return []
    if k not in TEX:
        w, h, f, gr = G_[k]
        if s18 != w << 16 | h or f != fmt: return []
        A = alpha(m, off, 1, f, w, h); A1 = alpha(m, off, 1, f, w, h, 1); TEX[k] = [] if A is None or A1 is None else [Tex(A, *g, A1) for g in sorted(gr, key=lambda g: -g[0] * g[1])]
    return TEX[k]
def program(vp):
    """the game's vertex program at a block with three changes: place and picture coordinate come from the grid"""
    if vp in progs: return progs[vp]
    W = []; x = vp
    while 1:
        w = m.u(x)
        if w == 0x20000: break
        c = w >> 18 & 0x7ff; me = w & 0x1ffc; V = m.words(x + 4, c) if c else (); x += 4 + 4 * c
        if 0xb80 <= me < 0xc00: W += V
    I = [vpx.decode(W[i:i + 4]) for i in range(0, len(W), 4)]; T = [vpx.text(i).strip() for i in I]; pos = [k for k, i in enumerate(I) if any(q and q.t == 'v' and i.inp == 0 for q in i.src)]; uv = [k for k, i in enumerate(I) if any(q and q.t == 'v' and i.inp == 8 for q in i.src)]
    used = {q.r for i in I for q in i.src if q and q.t == 'R'} | {i.vd for i in I} | {i.sd for i in I}; free = [r for r in range(1, 32) if r not in used][:2]; ok = len(pos) == 1 and len(uv) == 1 and T[uv[0]] == 'MOV TEX0, v.t0' and T[pos[0]].startswith('MAD R1.xyz, v.pos.xyzx, c[')
    if not ok: progs[vp] = None; print('program not known', hex(vp)); return None
    a, b = free; pre = ['MUL R%d, v.pos.xyxy, c[%d]' % (a, CB), 'MUL R%d.xyz, v.pos.x, c[%d]' % (b, CB + 2), 'MAD R%d.xyz, v.pos.y, c[%d], R%d' % (b, CB + 3, b), 'ADD R%d.xyz, R%d, c[%d]' % (b, b, CB + 4)]
    T[uv[0]] = 'ADD TEX0, R%d, c[%d]' % (a, CB + 1); T[pos[0]] = T[pos[0]].replace('v.pos.xyzx', 'R%d.xyzx' % b); N = [vpx.assemble(t) for t in pre + T]; E = [vpx.encode(i, k == len(N) - 1) for k, i in enumerate(N)]; progs[vp] = [E, None]; return progs[vp]
def sprite(v): return [struct.unpack('>4f', v[40 * i:40 * i + 16]) for i in range(4)], [[half(q) for q in struct.unpack('>4H', v[40 * i + 20:40 * i + 28])] for i in range(4)], [v[40 * i + 16:40 * i + 20] for i in range(4)], [v[40 * i + 36:40 * i + 40] for i in range(4)]
def project(c, P):
    """corners on the screen in pixels (x, y, w), from the constants the vertex program uses"""
    C = lambda k: np.array([f32(x) for x in c[k]]); p = np.array([P[0], P[1], P[2]]) * C(392)[3] + C(392)[:3]; q = p[0] * C(376) + p[1] * C(377) + p[2] * C(378) + C(379); r = q[0] * C(372) + q[1] * C(373) + q[2] * C(374) + q[3] * C(375); return r
LIMIT = .52 if 'mip1' in OPT or 'mip1all' in OPT else 1.05
def MAG(X, u0, u1, v0, v1, T): e = lambda a, b: math.hypot(X[a][0] - X[b][0], X[a][1] - X[b][1]); return min(e(1, 2), e(0, 3)) / max(abs(u1 - u0) * T.w, 1e-9), min(e(0, 1), e(2, 3)) / max(abs(v1 - v0) * T.h, 1e-9)
def look(d, k, vb, HD):
    """decides about one sprite: None or (constants, triangles, factor)"""
    r, c = d['r'], d['c']; v = m.b(vb + 160 * k, 160); P, U, col, n = sprite(v)
    if any(p[3] != -1.0 for p in P): ST['not a sprite'] += 1; return None
    if len(set(col)) != 1 or len(set(n)) != 1: ST['corners differ'] += 1; return None
    if not col[0][3]: ST['alpha 0'] += 1; return ('nothing',)
    S = [project(c, p) for p in P]; w = [s[3] for s in S]
    if min(w) < 4: ST['too near'] += 1; return None
    X = [(480 * s[0] / s[3], 360 * s[1] / s[3]) for s in S]; area = abs(sum(X[i][0] * X[(i + 1) & 3][1] - X[(i + 1) & 3][0] * X[i][1] for i in range(4))) / 2
    INFO.append([None, area, '%x' % r[0x1a00 >> 2], [tuple(round(q, 4) for q in U[i]) for i in (1, 3)], [round(x) for x in w]])
    if area < MINP: ST['cost small'] += area / 4 * 3.3
    if area < MINP: INFO[-1][0] = 'small'; ST['small'] += 1; return None
    (u0, v0, u0b, v0b), (u1, v1, u1b, v1b) = U[1], U[3]                                          # corner 1 = (u0, v0), corner 3 = (u1, v1)
    if U[0] != [u0, v1, u0b, v1b] or U[2] != [u1, v0, u1b, v0b]: ST['uv not straight'] += 1; INFO[-1][0] = 'uv'; return None
    for T in HD:
        i = math.floor((u0 + u1) / 2 * T.cols); j = math.floor((v0 + v1) / 2 * T.rows); ib = math.floor((u0b + u1b) / 2 * T.cols); jb = math.floor((v0b + v1b) / 2 * T.rows)
        if not (0 <= i < T.cols and 0 <= j < T.rows and 0 <= ib < T.cols and 0 <= jb < T.rows): continue
        ln = []                                                          # first and last line of the grid in u and v of the first picture; e = tolerance: less than half a texel
        for a, b, n, e, sz in ((u0, u1, i, T.cols, T.w), (v0, v1, j, T.rows, T.h)):
            A_0, A_1 = n / e, (n + 1) / e
            if a > b: A_0, A_1 = A_1, A_0
            s_ = 1 if b > a else -1
            ln.append((a if abs(a - A_0) * sz < .4 else A_0, b if abs(b - A_1) * sz < .4 else A_1, (a - A_0) * s_ * sz > -.4 and (A_1 - b) * s_ * sz > -.4))
        if not (ln[0][2] and ln[1][2]): continue
        # the second picture: same places of the sprite; its own nominal lines may be up to .45 texel away
        ku, kv = (u1b - u0b) / (u1 - u0), (v1b - v0b) / (v1 - v0); L0b, L1b = u0b + (ln[0][0] - u0) * ku, u0b + (ln[0][1] - u0) * ku; M0b, M1b = v0b + (ln[1][0] - v0) * kv, v0b + (ln[1][1] - v0) * kv
        nb = lambda n, e, fl: ((n + fl) / e, (n + 1 - fl) / e)
        fu, fv = int(u0 > u1), int(v0 > v1); e_ = max(abs(L0b - nb(ib, T.cols, fu)[0]), abs(L1b - nb(ib, T.cols, fu)[1])) * T.w; f_ = max(abs(M0b - nb(jb, T.rows, fv)[0]), abs(M1b - nb(jb, T.rows, fv)[1])) * T.h
        if max(e_, f_) > .45: continue
        mp = T.map if min(MAG(X, u0, u1, v0, v1, T)) >= 1.05 and 'mip1all' not in OPT else T.map2; K = mp[j, i] | mp[jb, ib]
        if fu: K = K[:, ::-1]
        if fv: K = K[::-1]
        break
    else: ST['no cell'] += 1; INFO[-1][0] = 'no cell'; return None
    # magnification: pixels per texel, smallest of the corners
    e = lambda a, b: math.hypot(X[a][0] - X[b][0], X[a][1] - X[b][1]); mx = min(e(1, 2), e(0, 3)) / max(abs(u1 - u0) * T.w, 1e-9); my = min(e(0, 1), e(2, 3)) / max(abs(v1 - v0) * T.h, 1e-9)
    if min(mx, my) < LIMIT: ST['cost'] += area / 4 * 3.3
    if min(mx, my) < LIMIT: ST['made smaller'] += 1; INFO[-1][0] = 'made smaller'; INFO[-1].append((round(mx, 2), round(my, 2))); return None
    best = None; W, Hh = e(1, 2) / abs(u1 - u0) / T.cols, e(0, 1) / abs(v1 - v0) / T.rows; bx_ = abs(X[1][0] * 0 + area) / 4
    RULE = [float(o[5:]) for o in OPT if o.startswith('rule=')]; cell = math.sqrt(area / (abs(u1 - u0) * T.cols * T.gx * abs(v1 - v0) * T.rows * T.gy))      # edge of the finest cell in pixels
    for f in (1, 2, 4, 8):
        if T.gx % f or T.gy % f or T.gx // f < 4 or T.gy // f < 4: continue
        if RULE and cell * f < RULE[0] and f < 8 and not (T.gx // f < 8 or T.gy // f < 8): continue
        Kf = coarse(K, f)
        for nm, KK in ((('f', fill(Kf)),) if RULE else (('', Kf), ('f', fill(Kf)))):
            R = rects(KK); T_ = tris(R); ax, bx = (X[2][0] - X[1][0]) / (abs(u1 - u0) * T.cols * KK.shape[1]), (X[0][0] - X[1][0]) / (abs(v1 - v0) * T.rows * KK.shape[0]); ay, by = (X[2][1] - X[1][1]) / (abs(u1 - u0) * T.cols * KK.shape[1]), (X[0][1] - X[1][1]) / (abs(v1 - v0) * T.rows * KK.shape[0])
            q = quads(T_, ax, ay, bx, by) if T_ else 0; cost = max(q * 3.0, len(T_) * 6.0) + q * .3
            if best is None or cost < best[0]: best = (cost, f, T_, q, nm, KK)
        if RULE: break
    box = quads([((0, 0), (1, 0), (0, 1)), ((1, 0), (1, 1), (0, 1))], X[2][0] - X[1][0], X[2][1] - X[1][1], X[0][0] - X[1][0], X[0][1] - X[1][1])
    if best[0] > .85 * box * 3.3: ST['cost'] += box * 3.3
    if best[0] > .85 * box * 3.3: ST['not worth it'] += 1; INFO[-1][0] = 'not worth it'; return None
    f = best[1]; sx, sy = 32 // T.gx * f, 32 // T.gy * f                                         # steps in the 33 x 33 table
    du, dv = (ln[0][1] - ln[0][0]) / 32, (ln[1][1] - ln[1][0]) / 32; dub, dvb = (L1b - L0b) / 32, (M1b - M0b) / 32; p0, p1, p2 = (np.array(P[i][:3], np.float64) for i in (0, 1, 2)); A = (p2 - p1) / (u1 - u0); Bv = (p0 - p1) / (v1 - v0); O = p1 + (ln[0][0] - u0) * A + (ln[1][0] - v0) * Bv
    con = [du, dv, dub, dvb, ln[0][0], ln[1][0], L0b, M0b, *(A * du), 0, *(Bv * dv), 0, *O, 0]; tri = [tuple(y * sy * 33 + x * sx for x, y in t[::-1]) for t in best[2]]; ST['meshes'] += 1; ST['triangles'] += len(tri); ST['box'] += box; ST['mesh'] += best[3]; ST['cells %d%s' % (T.gx // f, best[4])] += 1; ST['cost'] += best[0]
    return ('mesh', con, tri)
def emit(d):
    r, c = d['r'], d['c']; g = lambda x: r[x >> 2]
    if d['prim'] != 5 or g(0x1740) != 0x12842 or g(0x174c) != 0x12844 or g(0x1760) != 0x12843 or g(0x1764) != 0x12844 or g(0x1820) != 0x10 or g(0x1ff0) != 0x309: ST['other vertices'] += 1; return
    if g(0x310) != 1 or g(0x314) & 0xffff != 0x302 or g(0x318) not in (0x3030303, 0x10001) or g(0xa70) != 0: ST['other blending'] += 1; return
    if g(0x1a0c) >> 31 != 1: return
    HD = header(g(0x1a00), g(0x1a18), g(0x1a04) >> 8 & 0xff)
    if not HD: ST['picture without cells'] += 1; return
    n = sum(q for _, q in d['rng']) // 3; first = d['rng'][0][0]; ix = struct.unpack('>%dH' % n * 1, m.b(0xc0000000 + g(0x181c) + 2 * first, 2 * n)) if 0 else struct.unpack('>%dH' % (3 * n), m.b(0xc0000000 + g(0x181c) + 2 * first, 6 * n)); N = n // 2; K = [ix[6 * i] >> 2 for i in range(N)]
    if any(ix[6 * i:6 * i + 6] != tuple(4 * K[i] + q for q in (0, 1, 2, 2, 3, 0)) for i in range(N)): ST['other indices'] += 1; return
    vb = 0xc0000000 + g(0x1680); L = [look(d, k, vb, HD) for k in K]
    if not any(L): return
    pr = program(d['vp'])
    if not pr: return
    a0 = D.pos(); own = 0
    def plain(i, j):
        nonlocal own
        if own: D.cmd(0x1ea0, 0); D.cmd(0x1680, g(0x1680)); D.cmd(0x168c, g(0x168c)); D.cmd(0x16a4, g(0x16a4)); D.cmd(0x1740, 0x12842); D.cmd(0x174c, 0x12844); D.cmd(0x1764, 0x12844); D.cmd(0x1ff0, 0x309); D.cmd(0x181c, g(0x181c), g(0x1820)); D.cmd(0x1714, 0); own = 0
        if i < j: D.cmd(0x1808, 5); ranges(first + 6 * i, 6 * (j - i)); D.cmd(0x1808, 0)
    def ranges(f, n):
        V = []
        while n: q = min(n, 255 if n > 255 else n); q -= q % 3; V.append(q - 1 << 24 | f); f += q; n -= q
        D.w.append(0x40000000 | len(V) << 18 | 0x1824); D.w.extend(V)
    i = 0
    while i < N:
        j = i
        while j < N and L[j] is None: j += 1
        if j > i: plain(i, j)
        if j == N: break
        q = L[j]; i = j + 1
        if q[0] == 'nothing': continue
        if not own:
            if pr[1] is None: pr[1] = Out(0); E = pr[0]; sl = SLOT + sum(len(p[0]) for p in progs.values() if p and p[1] is not None and p is not pr); pr.append(sl); D.cmd(0x1e9c, sl); [D.cmd(0xb80, *[w for e in E[t:t + 8] for w in e]) for t in range(0, len(E), 8)]
            D.cmd(0x1ea0, pr[2]); D.cmd(0x1680, 0x80000000 | GRID - IO); D.cmd(0x1740, 1 << 16 | 4 << 8 | 2 << 4 | 7); D.cmd(0x174c, 0xffff2844); D.cmd(0x1764, 0xffff2844); D.cmd(0x1ff0, 0x209); D.cmd(0x181c, IBASE - IO, 0x11); D.cmd(0x1714, 0); own = 1
        k = K[j]; o = 160 * k; D.cmd(0x168c, g(0x168c) + o); D.cmd(0x16a4, g(0x16a4) + o); D.cmd(0x1efc, CB, *[u32f(x) for x in q[1]]); fi = len(IDX)
        IDX.extend(x for t in q[2] for x in t)
        if len(IDX) > fi: D.cmd(0x1808, 5); ranges(fi, len(IDX) - fi); D.cmd(0x1808, 0)
    plain(0, 0) if own else None
    D.w.append(0x20000000 | d['b'] - IO); JUMPS[d['a']] = 0x20000000 | a0 - IO; ST['draws changed'] += 1
t0 = time.time()
for d in draws(m, H[19]): emit(d)
print('%.1f s' % (time.time() - t0), dict(ST)); A_ = collections.Counter()
for q in INFO: A_[q[0]] += q[1]
print('area by reason', {k: int(v) for k, v in A_.items()})
if 'info' in OPT:
    for q in sorted(INFO, key=lambda q: -q[1])[:60]: print('  ', q)
print('own words %d, index numbers %d, jumps %d' % (len(D.w), len(IDX), len(JUMPS)))
assert 4 * len(D.w) < 0x5e000
buf = bytearray(m.b(POOL[rec], 0x300000)); o = OWN - POOL[rec]; buf[o:o + 4 * len(D.w)] = struct.pack('>%dI' % len(D.w), *D.w); o = GRID - POOL[rec]; buf[o:o + 4 * 33 * 33] = b''.join(bytes((x, y, 0, 0)) for y in range(33) for x in range(33)); o = IBASE - POOL[rec]; buf[o:o + 2 * len(IDX)] = struct.pack('>%dH' % len(IDX), *IDX)
for a, w in JUMPS.items(): struct.pack_into('>I', buf, a - POOL[rec], w)
open('sim/p_%s.bin' % rec, 'wb').write(buf)
if 'dry' in OPT: raise SystemExit
cmd = 'cd @BO3_WSL@/build/wf2/mem/mesh/sim && ./rsxsim_m @BO3_WSL@/logs/snap/%s/frame.cmd -t 3 -mem %x=p_%s.bin -stat b_%s -dump 31,36 -o b_%s' % (rec, POOL[rec], rec, rec, rec)
r = subprocess.run(['wsl', '-e', 'sh', '-c', cmd], stdin=subprocess.DEVNULL, capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1')); print((r.stdout + r.stderr)[-400:])
F = 's36_00f80000_960x720_cA.raw'; a, b = (np.fromfile('sim/%s_%s/%s' % (x, rec, F), 'u1').reshape(720, 960, 4).astype(int) for x in 'ab'); df = abs(a - b).max(2); print('picture after step 36: %d pixels differ, by steps:' % np.count_nonzero(df), np.bincount(df.ravel())[:40])
sys.path.insert(0, '@BO3@/build/wf2/sim'); import simtool
for x in 'ab': q = [d for d in simtool.stat('sim/%s_%s' % (x, rec)) if d['step'] == 36]; print(x, 'draws %d triangles %d groups %d pixels %d group x instructions %.1f M vertex work %d' % (len(q), sum(d['tri'] for d in q), sum(d['shadedq'] for d in q), sum(d['visible'] for d in q), sum(4 * d['shadedq'] * d['fpinst'] for d in q) / 1e6, sum(d['vp24'] * d['vpinst'] for d in q)))
