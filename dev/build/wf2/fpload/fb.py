"""fb.py: fast test bench for pixel programs: about 200 programs per second instead of 5 (one program per test draw, 8 test draws per picture, every one with a time stamp of the chip).
  python build/wf2/fpload/fb.py prefix SET [rounds]   whole programs of the game cut off after EVERY instruction: every step of the time shows where the chip begins a new pass -> res/prefix_SET.pkl, res/prefix_SET.txt
                                                      SET = p1, p2 (the 40 dearest programs of the horde picture, 20 each), t1 (14 dearest: thin versions), o1 (14 dearest: programs of fpopt), several with a comma
  python build/wf2/fpload/fb.py list SET              offline: what would be measured
  FBFAKE=1 ... tries everything out on the PC (the stub runs in ppcrun, a made-up model of the chip writes the time stamps)
Needs a running map (goes to the paused horde scene 0 by itself). The stub (c/fb.c, d64000, 1.7 KB, behind the room of version 20 for parts) sits in the two calls that draw the edge smoothing: first the pass itself, then the test draws into a part of it, then the pass again,
so the picture stays right. Programs of the game are only read, the test programs lie in unused chip memory (cdf00000..cdf7e000, checked to be zero before, cleared afterwards). Everything is put back at the end."""
import sys, os, struct, pickle, time, re, random; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); A = sys.argv[1:]; sys.argv = ['x']; W = '@BO3@/build/wf2/fpload/'; sys.path[:0] = [W, W + 'x', '@BO3@/src']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import exact; from exact import words, strip
FAKE = bool(os.environ.get('FBFAKE')); RES = 'x/fake/' if FAKE else 'res/'; AT = 0xd64000; SITES = [0x3d5ccc, 0x3d5d70]; CTL = 0x3db9a8; PLACE, SIZE, PLACES = 0xcdf00000, 0x1200, 112; SLOT, SLOTS = 512, 7100; K = 8; SX, SY = 960, 180; TEXO = {23, 24, 25, 47, 49}
bl = lambda a, t: 0x48000001 | (t - a) & 0x3fffffc
HALF = bytes.fromhex('00003f00') * 4
def notex(b):
    """form for the chip: all textures of the program read unit 0 (a picture of 4 x 4 pixels in the test: no waiting for memory), the marks of the unknown numbers become 0.5"""
    own = strip(bytes(b)); b = bytearray(b)
    for u, w, q in words(bytes(b)):
        if q >= 0 and own[q] >= 0: b[16 * q:16 * q + 16] = HALF
        if w[0] >> 24 & 63 in TEXO: v = w[0] & ~(15 << 17); struct.pack_into('>I', b, 16 * u, v >> 16 | (v & 0xffff) << 16)
    return bytes(b)
TRAP = 0x7fe00008; SIG = 0x46425354
def runs(a, d, least=0x1000):
    """parts of the code room (address a, bytes d) that hold only trap words: no program of the game, no part of somebody else -> [(from, to)]"""
    import numpy as np; w = np.frombuffer(d, '>u4'); k = [-1] + np.flatnonzero(w != TRAP).tolist() + [len(w)]; O = [((a + 4 * (x + 1) + 127) & ~127, a + 4 * y & ~127) for x, y in zip(k, k[1:])]; return [(x, y) for x, y in O if y - x >= least]
class Prog:
    """finished program with the words that belong to it"""
    def __init__(s, name, b, head):
        s.name = name; s.raw = b; L = words(b); s.n = L[-1][0] + (2 if L[-1][2] >= 0 else 1); s.b = notex(b[:16 * s.n]); s.ends = [u for u, w, q in L if w[0] >> 24 & 63 not in (0, 18, 61, 62)]; s.last = L[-1][0]; s.ins = L
        h = struct.unpack('>4B6H', head[:16]); kil = any(w[0] >> 24 & 63 == 18 for u, w, q in L); s.ctl = max(8, h[2]) << 24 | 0x400 | h[1] & 0xc0 | (0x80 if kil else 0); s.mask = h[4] & 63 | h[4] << 6 & 0x3ff000 | 32; s.units = h[6] & 0x3ff; s.bits = h[7] & 0x3ff | (h[8] & 0x3ff) << 16
def block(D, P, L, total=None):
    """data block at address D for the programs P and the list L = [(program, end unit)]"""
    U = {}; idx = []; o = 128 + 32 * len(P); T = b''; lists = b''
    for p in P: idx.append([U.setdefault(p.b[16 * i:16 * i + 16], len(U)) for i in range(p.n)])
    for p, x in zip(P, idx): T += struct.pack('>8I', D + o + len(lists), p.n, p.ctl, p.mask, p.units, p.bits, 0, 0); lists += struct.pack('>%dH' % len(x), *x) + bytes(len(x) % 2 * 2)
    li = o + len(lists); ls = b''.join(struct.pack('>I', a << 16 | e) for a, e in L); un = li + len(ls) + 15 & ~15
    h = struct.pack('>21I', 0, 0, len(L), K, SLOT, SX << 16, SY << 16 | 270, 960 << 16, 720 << 16, PLACE, SIZE, PLACES, 0, D + li, D + 128, D + un, 0, 0, 64 * K + 120, 0x00040004, 0x03c002d0)
    return (h.ljust(128, b'\0') + T + lists + ls).ljust(un, b'\0') + b''.join(U)
def code(D):
    import cload; cload.O = W + 'x/'; b, y = cload.build([W + 'c/fb.S', W + 'c/fb.c'], AT, ('DATA=%#xu' % D,), 'fb'); assert len(b) < 0x1000; return b, y
class Fast:
    def __init__(s):
        global ftp, get, T, send, ldfile
        if FAKE: import fbfake as m; ftp, get, T, send, ldfile = m.ftp, m.get, m.T, m.send, m
        else: from ps3 import ftp, get, T; from remote import send; import ldfile
        import fpx; fpx.f = s.f = ftp(); fpx.send, fpx.get, fpx.T, fpx.ldfile = send, get, T, ldfile; s.on = False
        z, = fpx.snap([(AT - 16, 0x1010)]); w = struct.unpack('>1028I', z); assert w[0] == SIG or set(w) == {TRAP}, 'the code room at %x is not free: only for builds with all SPE programs moved (bo3zmt..s) and without another part there' % AT; s.mine = [(AT - 16, AT + 0x1000)]
        if FAKE: tot = 0
        else: import crowd; tot = crowd.total()
        a = send(s.f, 'w32 %x 1f4; tp 857 -5331 128 0 0; wait 4000; tp 857 -5331 128 0 0; wait 300; pad 150 0008; wait 1500; gpu 1; wait 300; r32 19874e8 2; r32 %x; r32 %x; gpu 0' % (tot, SITES[0], SITES[1]), 40, 1.5, 6)
        m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); base, s.rep = int(m[1]), int(m[2], 16); q = re.search(r'019874e8: ([0-9a-f]+)', a); assert base and s.rep and int(q[1], 16) <= SLOT and SLOT + SLOTS <= base - 64, a
        for x in SITES: assert '%08x: %08x' % (x, bl(x, CTL)) in a, 'the call at %x is not the one of the game: %s' % (x, a)
        R = fpx.rooms(fpx.snap); s.D, s.end = max(((x + 127 & ~127, e) for x, e, _ in R), key=lambda r: r[1] - r[0]); print('data room %x..%x, reports %x' % (s.D, s.end, s.rep)); z, = fpx.snap([(PLACE, SIZE * PLACES)]); assert not any(z), 'the chip memory at %x is in use' % PLACE
        b, s.y = code(s.D); ldfile.load(s.f, [(AT - 16, struct.pack('>4I', SIG, 0, 0, 0)), (AT, b), (s.D, bytes(128))]); ldfile.load(s.f, [(x, struct.pack('>I', bl(x, s.y['.fb_draw']))) for x in SITES]); s.on = True; s.ms = 60.
    def run(s, P, L, order=1):
        """[(program number, end unit)] -> [ms] ; the first draw of every picture is thrown away (program 0 whole)"""
        import fpx; G = [L[i:i + K - 1] for i in range(0, len(L), K - 1)]; O = []; most = SLOTS // (K + 1)
        for j in range(0, len(G), most):
            H = G[j:j + most]; M = [x for g in H for x in [(0, P[0].last)] + g + [g[-1]] * (K - 1 - len(g))]; b = block(s.D, P, M); assert s.D + len(b) <= s.end, 'too much data: %d bytes' % len(b); ldfile.load(s.f, [(s.D, b + bytes(-len(b) % 4))])
            n = len(H); w = min(28000, int(n * s.ms + 700)); c = 'w32 %x 1; wait %d' % (s.D, w); t0 = time.time()
            for _ in range(12):
                f = s.f; a = send(f, c + '; snap %x 80 %x %x' % (s.D, s.rep + 16 * SLOT, 16 * n * (K + 1)), 60, 1., w / 1000); assert 'snap ok' in a, a[-300:]; d = get(f, T + 'tee_dump.bin'); h = struct.unpack_from('>21I', d, 72); assert struct.unpack_from('>2I', d, 64) == (s.D, 128)
                if h[1] >= len(M): break
                w = 3000; c = 'wait %d' % w
            assert h[1] == len(M) and h[16] == n, 'not finished: %s' % (h,); x = struct.unpack_from('>%dQ' % (2 * n * (K + 1)), d, 64 + 8 + 128 + 8)[::2]; s.cal = []
            for i, g in enumerate(H): t = [(x[i * (K + 1) + k + 1] - x[i * (K + 1) + k]) / 1e6 for k in range(K)]; s.cal.append(t[0]); O += t[1:1 + len(g)]
            print('   %d pictures, %d test draws, %d skipped, %.1f s, program 0 as the first draw %.4f ms' % (n, len(M), h[17], time.time() - t0, sorted(s.cal)[len(s.cal) // 2]))
        return O
    def close(s):
        try:
            if s.on: ldfile.load(s.f, [(x, struct.pack('>I', bl(x, CTL))) for x in SITES]); print(send(s.f, 'wait 400; mcall %x; wait 100' % s.y['.fb_clear'], 15, 1.5).strip()[-60:]); s.on = False; ldfile.load(s.f, [(a, struct.pack('>I', TRAP) * ((e - a) // 4)) for a, e in s.mine])       # code room as it was
        finally: print(send(s.f, 'pad 150 0008; wait 900; where', 12, 1.5).strip()[-120:]); s.f.quit()
# ---------------------------------------------------------------- the programs
def chain():
    """known programs for the clock: 60 times MAD R2 with three registers (1 cycle each)"""
    from fpasm import ins, prog; b = prog([ins('TEX', 'H0', 'TEX0')] + [ins('MOV', 'R%d' % (2 + i), 'TEX%d' % i) for i in range(4)] + [ins('MAD', 'R2', 'R2', 'R3', 'R4') for _ in range(60)] + [ins('MOV', 'H0', 'H0')]); return Prog('chain of 60 MAD', b, struct.pack('>4B6H', 15, 4, 6, 0, 0x0f00, 0, 0xf, 0xfff0, 0, 0))
def top(n):
    """names of the dearest programs of the horde picture by what the chip measured (fpcost.txt, 'cost 40')"""
    t = open('@BO3@/build/wf2/fpcost.txt', encoding='utf8', errors='replace').read(); O = {}
    for m in re.finditer(r'(?m)^p\d+ +([+-]\d\.\d+) ms[^\n#]*#([0-9a-f]{8})', t[:t.index('each opt')]): O[m[2]] = float(m[1])
    return [k for k, v in sorted(O.items(), key=lambda q: q[1])[:n]], O
MEMO = {}
def sets(*names):
    """{set name: [Prog]}; the finished programs the pictures use (way 2 of the jumps)"""
    import jres; from tpl import Tpl; F = pickle.load(open(W + 'x/final.pkl', 'rb')); N, _ = top(40); O = {x[0].split('#')[-1][:8]: x for x in F}; J = []
    for name in names:
        if name in ('p1', 'p2'): J += [(name, k, 'old', O[k][2], O[k][3], O[k][0]) for k in (N[:20] if name == 'p1' else N[20:])]
        elif name == 't1':
            for v in 'CD': Q = {x[0].split('#')[-1][:8]: x for x in pickle.load(open(W + 'x/thin%s.pkl' % v, 'rb'))}; J += [(name, k, 'thin' + v, Q[k][3], Q[k][2], Q[k][0]) for k in N[:14] if k in Q and Q[k][3] is not None]
        elif name == 'o1':
            J += [(name, k, 'opt', O[k][4], O[k][3], O[k][0]) for k in N[:16] if O[k][4] is not None]
            for v in ('game', 'thin', 'mine'):                      # fpopt's newer orders for the programs that were really measured slower in the scene (best_0001.txt)
                p = '@BO3@/build/wf2/fpopt/cl/v_%s.pkl' % v; Q = {x[0].split('#')[-1][:8]: x for x in pickle.load(open(p, 'rb'))} if os.path.exists(p) else {}
                J += [(name, k, 'v_' + v, Q[k][3], Q[k][2], Q[k][0]) for k in ('42543fa8', 'c6e1e8b3', '96056a8a', 'ab85134c', 'ad75c829') if k in Q]
        else: assert 0, name
    R = {n: [chain()] for n in names}; T = [Tpl(j[3] + bytes(32), j[4]) for j in J]; P = []
    for t in T: exact.SWNO[0] = {c: i for i, c in enumerate(exact.switches(t))} if t.sw & 8 else {}; P.append(exact.mark(t, 2))
    g = [i for i, t in enumerate(T) if t.sw & 8]
    for i, (e, r) in zip(g, jres.run([P[i] for i in g]) if g else []): assert not e; P[i] = r
    for (n, k, tag, _, _, nm), t, p in zip(J, T, P): R[n].append(Prog('%s %s' % (nm, tag), p, t.head))
    return R
def prefix(P):
    """list of all cuts: (program, unit of the last instruction)"""
    return [(i, u) for i, p in enumerate(P) for u in p.ends]
def report(name, P, L, V):
    """V = {(program, end): [ms]}: cycles after every instruction"""
    import fpdis; med = lambda v: sorted(v)[len(v) // 2]; c = [(e, med(V[0, e])) for e in P[0].ends if (0, e) in V]; x = [q for q in c if 10 <= q[0] < 64]; n = len(x); mx, my = sum(a for a, _ in x) / n, sum(b for _, b in x) / n; g = sum((a - mx) * (b - my) for a, b in x) / sum((a - mx) ** 2 for a, _ in x)
    O = ['clock: one MAD = %.5f ms for %d pixels -> %.0f MHz with 24 pipes; scatter of the straight line %.5f ms' % (g, SX * SY, SX * SY / 24 / g / 1000, (sum((b - my - g * (a - mx)) ** 2 for a, b in x) / n) ** .5)]; z = my - g * (mx - 4); C = {}
    for i, p in enumerate(P):
        T = [l for l in fpdis.dec(p.b, 3000)[0]]; O.append('== %s: %d units, control %08x' % (p.name, p.n, p.ctl)); last = 0.; D = {}
        for (u, w, q), l in zip(p.ins, T):
            v = V.get((i, u)); y = (med(v) - z) / g if v else None; D[u] = y; O.append('  %3d  %8s %7s  %s' % (u, '%.2f' % y if v else '', '%+.2f' % (y - last) if v else '', ' '.join(l.split())[:110])); last = y if v else last
        C[p.name] = D
    open(W + RES + 'prefix_%s.txt' % name, 'w', newline='\n', encoding='utf8').write('\n'.join(O) + '\n'); return O[0], C
if __name__ == '__main__' and A and A[0] == 'list':
    for n, P in sets(*A[1].split(',')).items():
        L = prefix(P); print(n, len(P), 'programs', len(L), 'cuts', len(block(0x1362800, P, L)), 'bytes'); [print('  ', p.name, p.n, 'units', len(p.ends), 'cuts, control %x mask %x coordinates %x %x' % (p.ctl, p.mask, p.units, p.bits)) for p in P]
elif __name__ == '__main__' and A and A[0] == 'prefix':
    R = int(A[2]) if len(A) > 2 else 2; S = sets(*A[1].split(',')); B = Fast(); rnd = random.Random(5)
    try:
        for n, P in S.items():
            L = prefix(P); V = {}
            for r in range(R):
                M = L[:]; rnd.shuffle(M)
                for x, t in zip(M, B.run(P, M)): V.setdefault(x, []).append(t)
                pickle.dump(dict(progs=[(p.name, p.b, p.ctl, p.mask, p.ends) for p in P], ms=V, area=(SX, SY)), open(W + RES + 'prefix_%s.pkl' % n, 'wb'))
            print(n, report(n, P, L, V)[0])
    finally: B.close()
