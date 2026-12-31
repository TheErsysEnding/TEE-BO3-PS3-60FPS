"""t_marks.py [fire|r20]: marks per draw inside of r_draw_lit: input = the surfaces that the changed job fx_draw writes for this snapshot (simulated before, /tmp/fxjob) and the numbers that fxp writes into the materials (its machine code in the interpreter).
Checked in the finished commands and records: same triangles in the same order, every pixel constant the same except z, w of constant 0, and these are what the bytes of the surfaces and the material say."""
import sys; A = sys.argv[1:]; sn = A[0] if A else 'fire'; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/fx/lit', '@BO3@/build/wf2/fx/lit/pc', '@BO3@/src/ppc', '@BO3@/src', '@BO3@/build/wf2/fpload', '@BO3@/build/wf2/fx/pd']
from jr import *; import mkpiece, ppcrun, subprocess
EA = 0xd42000; WORK = 0x2c9e700; ONE = 0x3f800000; m = Mem(sn); FE = m.u(0xe0be58); PD = '@BO3@/build/wf2/fx/pd/'
def materials():
    """{address of constant 0: 16 bytes} as fxp leaves them"""
    r = subprocess.run(['wsl', '-e', 'nm', '@BO3_WSL@/build/wf2/fx/pd/part/fxp.elf'], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout; sym = {l.split()[2]: int(l.split()[0], 16) for l in r.split('\n') if len(l.split()) == 3}
    M = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn); M.write(0xd3c000, open(PD + 'part/fxp.bin', 'rb').read()); M.write(0x2c9e000, bytes(48)); M.call(sym['.fxp_end']); print('fxp', M.r32(0x2c9e000, 12)); P = {}; MA = {}
    for i in range(4117):
        a = 0x137da40 + 0x28 * i; w = [int(x) for x in m.arr(a, 10)]; n = w[5] >> 4 & 63
        if not (0x30000000 <= w[8] < 0x39f00000): continue
        try: t = m.arr(w[8], 8 * n)
        except KeyError: continue
        for k in range(n):
            if t[8 * k] == 0x5daffd11:
                q = w[8] + 32 * k + 16; MA[a] = q; d = M.read(q, 16)
                if d != t[8 * k + 4:8 * k + 8].tobytes(): P[q] = d
    M.close(); return P, MA
def surfaces(v):
    b = subprocess.run(['wsl', '-e', 'cat', '/tmp/fxjob/%s_%s.out' % (v, sn)], stdin=subprocess.DEVNULL, capture_output=True).stdout; o = 0; T = {}; K = []
    while o < len(b):
        a, n = struct.unpack_from('>2I', b, o); d = b[o + 8:o + 8 + n]; o += 8 + n
        if FE + 0x40000 <= a < FE + 0x44000 and n == 16: T[(a - FE - 0x40000) // 16] = d
        if n == 8: K.append(struct.unpack('>Q', d)[0])
    return T, sorted(k for k in K if (k & 0xffff) in T)
def constants(x):
    """[(index numbers, base, constants of the pixel program {n: 16 bytes}, template)] of all draws"""
    RC = {}; P = x.puts
    for i, (a, d) in enumerate(P):
        if len(d) == 16 and d[0] == 0xca: RC[struct.unpack_from('>I', d, 12)[0]] = (d, P[i + 1][1])
    O = follow2(x, True); cur = {}; D = []; ix = None; R = {}; tp = None; seen = 0; done = set()
    for a, w, V in O:
        for r in [r for r in RC if 0 <= a - r < 0x200 and r not in done]:                   # the record belongs to the free place in front of this command
            done.add(r); d, v = RC[r]; seen += 1; n, full = d[6], d[7]; t = d[8:12]; mk = int.from_bytes(v[:16], 'big') if n else 0
            if full: cur = {}; tp = t
            if t != tp: print('PLACE %x in front of %x, record %s, template before %s; places near' % (r, a, d.hex(), tp.hex()), ['%x' % z for z in sorted(RC) if abs(z - r) < 0x300], 'commands near', ['%x' % z[0] for z in O if abs(z[0] - r) < 0x100])
            assert t == tp; q = 16; cur = dict(cur)
            for k in range(128):
                if mk >> (127 - k) & 1: cur[k] = v[q:q + 16]; q += 16
            assert (q - 16) // 16 == n
        if type(w) is str: continue
        me = w & 0xfffc
        for k, v in enumerate(V):
            y = me if w >> 30 & 1 else me + 4 * k
            if y == 0x1808:
                if v: ix = []
                else: D.append((tuple(ix), R.get(0x181c), cur, tp, dict(R)))
            elif y == 0x1824: ix += range(v & 0xffffff, (v & 0xffffff) + (v >> 24) + 1)
            else: R[y] = v
    assert seen == len(RC), ('records', seen, len(RC)); return D
P, MA = materials(); EXTRA = []
if os.environ.get('NDZ'):                                       # programs and marks of post/nd (depth buffer instead of the copy) in place of fxp: its loader and its view hook in the interpreter
    sys.path[:0] = ['@BO3@/build/wf2/post/nd']; N_ = __import__({'2': 'ndlib2', '3': 'ndlib3'}.get(os.environ['NDZ'], 'ndlib')); M_ = N_.machine(sn); hd_ = M_.r32(0xe0be58)
    for f_, g_ in (('.ndz_end', {}), ('.ndz_views', {'r20': m.u(FE + 0xda2cc)})): r_ = M_.call(N_.sym[f_], regs=g_); assert not r_.abi and r_.stop == 'ret'
    CH = [(a_, b_) for a_, o_, b_ in M_.changed() if a_ < 0x40000000]; P = {q: M_.read(q, 16) for q in MA.values() if M_.read(q, 16) != m.arr(q, 4).tobytes()}; M_.close(); EXTRA = [(N_.AT, N_.code)] + CH; print('post/nd: pieces changed', len(CH), 'constants', len(P))
T, K = surfaces('new'); TWO = 0x40000000
if 'two' in A:                                               # the form of post/nd: every other material has w = 2 in place of 1
    for i, q in enumerate(sorted(P)):
        if i & 1 and P[q][12:] == struct.pack('>I', ONE): P[q] = P[q][:12] + struct.pack('>I', TWO)
    print('materials with w = 2:', sum(v[12:] == struct.pack('>I', TWO) for v in P.values()))
print('constants changed by fxp', len(P), 'surfaces', len(T), 'keys', len(K), 'marks', collections.Counter(T[k & 0xffff][15] for k in K))
old = m.arr(m.u(m.u(m.u(FE + 0xda2cc) + 1904) + 48 * 19), 2 * m.u(m.u(m.u(FE + 0xda2cc) + 1904) + 48 * 19 + 4)); old = [int(old[2 * i]) << 32 | int(old[2 * i + 1]) for i in range(len(old) // 2)]; cl = [k for k in old if k >> 52 & 15 == 11]; print('places of the clouds in the list', [i for i, k in enumerate(old) if k >> 52 & 15 == 11], 'numbers of the surfaces rising', all((a & 0xffff) < (b & 0xffff) for a, b in zip([k for k in old if k >> 52 & 15 == 9], [k for k in old if k >> 52 & 15 == 9][1:]))); print('types in the list of the picture', collections.Counter(k >> 52 & 15 for k in old), 'sorted', old == sorted(old), 'shape', '%016x %016x' % (old[0], K[0]))
K.sort(key=lambda k: k & 0xffff); j = next(i for i, k in enumerate(old) if k in cl); keys = K[:j] + cl + K[j:]; R_ = mkpiece.build(); base = open(IMG, 'rb').read(); im, pc = mkpiece.image(R_, EA, WORK)
if os.environ.get('TALL'):                                      # everything out of a finished build with the parts of all others
    import talllib as TL; EA, WORK = TL.AT, TL.WORK; base, im = TL.job(False), TL.job(True); pc = TL.rd(EA, TL.SIZE + 15 & ~15); print('drawing job out of', TL.TALL)
elif os.environ.get('BUILD'):                                     # bytes and words of partlive.py on the job program of this build
    A_ = sys.argv; sys.argv = ['x', os.environ['BUILD']]; import t_build; sys.argv = A_; base = t_build.program(); im, B_, _o = t_build.part(H + 'pc/live/part.json'); pc = [b for a, b in B_ if a == EA][0]; pc = pc + bytes(-len(pc) % 16)
open(H + 'pc.img', 'wb').write(pc[:R_['n']])
if build('jn', im, [H + 'pc.img@34000']): sys.exit('compile')
posb = m.u(0x1967880 + 108) + 16; pt = [(FE + 0x40000 + 16 * i, d) for i, d in T.items()] + EXTRA + list(P.items()); W = lambda sw: [(EA, pc), (WORK, P32(sw, posb, (0x32b7e000 - 0x30000000) | 0x80000000, 0))]
a, = multi('jo', base, [dict(fd=FE, put=pt, keys=keys)], m, puts=True); b, c = multi('jn', im, [dict(fd=FE, put=pt + W(0), keys=keys), dict(fd=FE, put=pt + W(3), keys=keys)], m, puts=True)
D0, D1, D2 = constants(a), constants(b), constants(c); XA, XB, XC = a, b, c; print('draws', len(D0), '->', len(D1), 'switched off', len(D2), '| SPE %.4f -> %.4f ms (off %.4f)' % tuple(x.cyc / 3.192e6 for x in (a, b, c)))
assert D0 == D2, 'switched off: not the same as the original'
AD = {}                                                        # index address -> record, material
for k in K: d = T[k & 0xffff]; t, ia = struct.unpack('>2I', d[:8]); AD[ia] = (t, d[15], m.u(0x1975580 + 4 * (k >> 32 & 0xfff)))
def cut(D):
    """triangles one after the other: (first number, base, constants without z, w of constant 0, template)"""
    o = []
    for ix, bs, c, tp, R in D:
        if len(ix) in (6144,) or (bs, ix[0]) not in S: o.append(('cloud', tp)); continue
        k = {n: v for n, v in c.items() if n}; k[0] = c[0][:8]; k = tuple(sorted(k.items())); o += [(bs + 2 * ix[i], bs + 2 * ix[i + 2], k, tp) for i in range(0, len(ix), 3)]
    return o
S = set()
for ia in AD: S.add((None, ia))
ok = bad = 0; C = collections.Counter(); S = set(); px = collections.Counter()
for D in (D0, D1):
    for ix, bs, c, tp, R in D:
        ba = 0xc0000000 + bs if bs < 0x10000000 else None
        if ba and ba + 2 * ix[0] in AD: S.add((bs, ix[0]))
for ix, bs, c, tp, R in D1:
    if (bs, ix[0]) not in S: C['not a sprite surface'] += 1; continue
    p = 0; E = set()
    while p < len(ix): t, f, ma = AD[0xc0000000 + bs + 2 * ix[p]]; assert ix[p + 3 * t - 1] == ix[p] + 3 * t - 1; x, y, z, w = struct.unpack('>4I', P.get(MA[ma]) or m.arr(MA[ma], 4).tobytes()); E.add((x, y, ONE if f & 0x16 == 0x10 and w in (ONE, TWO) else z, ONE | 0x80000000 if f & 0x20 and w in (ONE, TWO) else w)); p += 3 * t
    assert p == len(ix); g = struct.unpack('>4I', c[0]); good = E == {g}; ok += good; bad += not good; C['one picture' if g[2] else 'two pictures', 'no soft edge' if g[3] >> 31 else 'soft edge'] += 1; px['no soft edge' if g[3] >> 31 else 'soft edge'] += len(ix) // 3
print('draws with the right marks', ok, 'wrong', bad, dict(C), 'triangles', dict(px)); 
X, Y = cut(D0), cut(D1); q = next((i for i in range(min(len(X), len(Y))) if X[i] != Y[i]), None); print(len(X), len(Y), q, X[q - 1:q + 2] if q is not None else '', Y[q - 1:q + 2] if q is not None else '') if X != Y else 0; assert X == Y, 'other triangles or constants'; print('same triangles in the same order, all other pixel constants the same: right (%d triangles)' % sum(1 for x in cut(D1) if x[0] != 'cloud')); assert not bad
def recs(x): q = [d for a, d in x.puts if len(d) == 16 and d[0] == 0xca]; return len(q), sum(1 for d in q if d[7])
PR = lambda D: len({(tuple(sorted(c.items())), tp) for ix, bs, c, tp, R in D})
print('records for the shortener (all, complete ones): original %s, with the marks %s, switched off %s; different finished programs %d -> %d' % (recs(XA), recs(XB), recs(XC), PR(D0), PR(D1)))
def red(x):
    """records that change nothing: same template, and every number in them is the one the program has already; -> (how many, of these with constant 0 alone, all records by (complete, constants))"""
    cur = {}; tp = None; P_ = x.puts; n = n0 = 0; C_ = collections.Counter(); L = [(a, d, P_[i + 1][1]) for i, (a, d) in enumerate(P_) if len(d) == 16 and d[0] == 0xca]; L.sort(key=lambda r: 0)
    for a, d, v in L:
        full = d[7]; mk = int.from_bytes(v[:16], 'big'); q = 16; new = {}
        for k in range(128):
            if mk >> (127 - k) & 1: new[k] = v[q:q + 16]; q += 16
        C_[full, tuple(sorted(new)) if not full else 'complete'] += 1
        if full: cur = dict(new); tp = d[8:12]; continue
        if d[8:12] == tp and all(cur.get(k) == z for k, z in new.items()): n += 1; n0 += list(new) == [0]
        cur.update(new); tp = d[8:12]
    return n, n0, dict(C_)
for t_, x in (('original', XA), ('with the marks', XB)): print(t_, 'records that change nothing: %d, of these only constant 0: %d; kinds %s' % red(x))
