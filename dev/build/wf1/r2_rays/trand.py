"""trand.py snap client|server number seed [part]: random rays towards figures (single calls of 1932c0 / 5f0c58), old program (zm_t35s) against my part; tables of all parts are filled first. Compared: the whole answer, all changed memory except the tables"""
import sys, random, math, time; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import at
snap, side, N, seed = A[0], A[1], int(A[2]), int(A[3]); part = A[4] if len(A) > 4 else 'fig'; rnd = random.Random(seed); CL = side == 'client'
m = rig(snap, 'main' if CL else 'server'); m.option('cleanstack', 1); m.keep(); W, S, K = load_parts(m, part.split(','), on=False); FN = 0x1932c0 if CL else 0x5f0c58
if CL: m.hook(FN, stop=True); r = m.call(0xd5d68, 0, check=False); assert r.stop in ('hook', 'addr'), m.where(r); m.unhook(FN); m.keep(); m.ext(); R = r.regs.copy(); R.lr = 0xfffffff0
else: R = at(m, 'server', FN, 1)
MASK = [0x280a893, 0x2280e803, 0x280e813, 0x280b001, 0x2806831, 0x1, 0x2000, 0x10, 0x2280e893] if len(A) < 6 else [int(A[5], 16)]
r = R.r; res, sa, ea = r[3] & 0xffffffff, r[4] & 0xffffffff, r[5] & 0xffffffff; fa = r[6] & 0xffffffff
# targets
T = []
if CL:
    cg = m.r32(0xf373fc)
    for n in range(1, 1022):
        o = cg + 1592 * n
        if m.r32(o + 592) == n and m.read(o + 2, 1)[0] in (18, 20): b = m.rf(o + 64, 6); T.append((n, [(b[i] + b[i + 3]) / 2 for i in range(3)], m.read(o + 2, 1)[0]))
else:
    base, sz = m.r32(0x249d3d0), m.r32(0x249d3d4)
    for n in range(1, 1022):
        e = base + sz * n; f = struct.unpack('>H', m.read(e + 464, 2))[0]
        if m.r32(e) == n and f & 6 and m.read(e + 506, 1)[0] in (2, 10): b = m.rf(0x24933d0 + 32 * n + 8, 6); T.append((n, [(b[i] + b[i + 3]) / 2 for i in range(3)], m.read(e + 506, 1)[0]))
T = [t for t in T if all(abs(x) < 50000 for x in t[1])]; print(snap, side, len(T), 'targets', {k: sum(t[2] == k for t in T) for k in {t[2] for t in T}}, flush=True)
Z = [t for t in T if t[2] != 10]
def ray():
    t = rnd.choice(Z if rnd.random() < 0.85 else T); c = [t[1][0] + rnd.uniform(-25, 25), t[1][1] + rnd.uniform(-25, 25), t[1][2] + rnd.uniform(-50, 45)]; a, z = rnd.uniform(0, 2 * math.pi), rnd.gauss(0, 0.5); d = [math.cos(a) * math.cos(z), math.sin(a) * math.cos(z), math.sin(z)]
    k = rnd.random(); n0, n1 = (rnd.uniform(20, 60), rnd.uniform(0, 60)) if k < 0.2 else (rnd.uniform(50, 1500), rnd.uniform(-20, 8000)) if k < 0.9 else (rnd.uniform(0, 30), rnd.uniform(-10, 30))
    return [c[i] - d[i] * n0 for i in range(3)], [c[i] + d[i] * n1 for i in range(3)], rnd.choice(MASK)
def words(on):
    for a, o, w in W: m.w32(a, w if on else o)
def one(s, e, mk, on):
    words(on); m.wf(sa, *s); m.wf(ea, *e); q = R.copy()
    if CL: q.r[7] = mk
    else: m.w32(fa, mk)
    x = m.go(q, 3 * 10 ** 6, False); return x
def out(x):
    M = {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not WLO <= a + i < WHI}
    for a, o, w in W:
        for i in range(4): M.pop(a + i, None)
    return x.stop, x.r3 & 0xffffffff, m.read(res, 64), M
for on in (0, 1):                                                          # fill the tables of the old and of the new parts
    for i in range(120): x = one(*ray(), on); assert x.stop == 'ret', m.where(x)
    wk = m.read(WLO, WHI - WLO); m.reset(); m.write(WLO, wk); m.keep()
stk = lim = bad = hits = n0 = n1 = 0; t0 = time.time(); ent = {}; fr = 0
for i in range(N):
    s, e, mk = ray(); x = one(s, e, mk, 0); a = out(x); n0 += x.n; m.reset(); x = one(s, e, mk, 1); b = out(x); n1 += x.n; wk2 = m.read(K[0][1] + 32, 48) if K else bytes(48); m.reset(); en = struct.unpack_from('>H', a[2], 40)[0]; lim += a[0] != 'ret'; hits += en in {t[0] for t in T}; ent[en] = 1
    if a != b and a[:3] == b[:3]:                                              # addresses of variables on the stack that were left in the work room of the animations depend on the depth of the stack only
        dw = {q & ~3 for q in set(a[3]) | set(b[3]) if a[3].get(q) != b[3].get(q)}; rd = lambda M, q: int.from_bytes(bytes(M.get(q + i, m.read(q + i, 1)[0]) for i in range(4)), 'big')
        if all(rd(a[3], q) >> 21 == rd(b[3], q) >> 21 == 0xd0000000 >> 21 for q in dw): b = a; stk += 1
    if a != b:
        bad += 1
        if bad < 6 and a[0] == b[0] == 'ret': d = sorted(q for q in set(a[3]) | set(b[3]) if a[3].get(q) != b[3].get(q)); print('DIFFERENT', i, s, e, '%x' % mk, a[:2], b[:2], 'answer same' if a[2] == b[2] else (a[2].hex(' ', 4), b[2].hex(' ', 4)), ranges(d)[:8])
print('%s %s: %d rays, %d hit a figure (%d different ones), %d DIFFERENT, %d did not end, %d only stack addresses; instructions %d -> %d; counters %s; %.0f s' % (snap, side, N, hits, len(ent), bad, lim, stk, n0 / N, n1 / N, struct.unpack('>12I', wk2), time.time() - t0)); m.close()
