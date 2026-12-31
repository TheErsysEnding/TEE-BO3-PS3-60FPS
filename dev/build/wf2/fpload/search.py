"""search.py: the chip itself looks for the fastest order and register use of whole pixel programs (hill climbing on the fast bench of fb.py, no model of the chip).
  python build/wf2/fpload/search.py world SECONDS [seed]       the dearest programs of the walls, floors and figures -> res/search_world.pkl, res/search_world.txt (saved every generation, can be stopped with a file res/STOP)
  python build/wf2/fpload/search.py FILE.pkl SECONDS [seed]    other programs: [(name, [start programs as bytes in the chip's form, straight, without jumps], head of the template (16 bytes), weight)]
                                                               (weight = ms of the picture per cycle of this program; the start programs of one name may calculate different things: every family is searched by itself)
  python build/wf2/fpload/search.py list world                 offline: the start programs
  python build/wf2/fpload/search.py res/search_X.pkl SECONDS    goes on with the result of an earlier run -> res/search_search_X.pkl
  FBFAKE=1 ... tries it out on the PC with a made-up chip
Every variant is proved on the PC before it is sent (c/srch.c: same formula = same operations on the same numbers). About 1500 variants per load, every one drawn once; the good ones again and again.
Changes of different children of one parent that touch different parts of the program are put together (proved again), so many small gains are collected in every generation."""
import sys, os, struct, pickle, time, random, zlib, collections; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); ARG = sys.argv[1:]; sys.argv = ['x']; W = '@BO3@/build/wf2/fpload/'; sys.path[:0] = [W, W + 'x', '@BO3@/src']
import fb, gen; from fb import *; from exact import words, strip
if os.environ.get('REAL'): import real
KINDS = int(os.environ.get('KINDS', '15'))        # which moves gen.py uses: 1 self moves, 2 cut them, 4 fences, 8 merge / split / drop instructions, read a value from another place
LIGHT = .003                                      # programs that cost less than this (ms of the picture per cycle) are only measured, not searched
CODEROOM = 0xd46400, 0xd63f00                   # dead code of the game (trap words) between the room of version 20 for parts (up to d46280) and the stub of the bench
END = 0x10000; CH = {}; VOLS = {}; RES = W + ('x/fake/' if FAKE else 'res/'); K = 28            # test draws per picture: at most four pictures of them fit into the ring of programs (112 places)
def units(b):
    """marked program -> list of units in the form for the chip (without the end mark), unit of the last instruction"""
    o = []; i = 0; n = len(b) // 16; last = 0
    if len(CH) > 60000: CH.clear()
    while i < n:
        u = b[16 * i:16 * i + 16]; c = CH.get(u)
        if c is None:
            w = [x >> 16 | (x & 0xffff) << 16 for x in struct.unpack('>4I', u)]; two = not w[2] >> 31 and any(x & 3 == 2 for x in w[1:]); v = w[0] & ~1
            if w[0] >> 24 & 63 in TEXO: v &= ~(15 << 17)
            c = CH[u] = (struct.pack('>I', v >> 16 | (v & 0xffff) << 16) + u[4:], two)
        o.append(c[0]); last = i; i += 1
        if c[1]:
            k = b[16 * i:16 * i + 16]; v = struct.unpack('>4I', k); o.append(HALF if all((x & 0xffff) >> 7 == 0xff and x >> 16 & 0xff == j for j, x in enumerate(v)) and any(x >> 24 | x & 0x7f for x in v) else k); i += 1
    return o, last
class Quick(Fast):
    """programs in three pieces, many small programs per load"""
    def __init__(s):
        import cload; cload.O = W + 'x/'; keep = fb.code; fb.code = s.code; super().__init__(); fb.code = keep; import fpx; z, = fpx.snap([(CODEROOM[0], CODEROOM[1] - CODEROOM[0])]); s.mine += fb.runs(CODEROOM[0], z); s.rooms = sorted(s.mine[1:] + [(x + 127 & ~127, e) for x, e, _ in fpx.rooms(fpx.snap) if x + 127 & ~127 != s.D], key=lambda r: r[0] - r[1]); s.per = 70.; print('rooms for lists', ' '.join('%x..%x' % r for r in s.rooms)); s.t = collections.Counter(); s.old = None
        if not FAKE: print('looking at the floor (short pictures):', s.talk('pad 150 0008; wait 900; tp 857 -5331 128 80 0; wait 900; pad 150 0008; wait 1500; where', 5).strip()[-160:])
    def talk(s, text, first):
        """like remote.send with shorter pauses: 4 to 5 requests per load, about 0.5 s between them"""
        if FAKE: return fb.send(s.f, text, 60, .7, first)
        from ps3 import put; T = fb.T
        if s.old is None: s.old = fb.get(s.f, T + 'tee_auto_ok.txt'); time.sleep(1)
        time.sleep(.9); put(s.f, ('\n'.join(x.strip() for x in text.split(';')) + '\nend\n').encode(), T + 'tee_auto.txt'); time.sleep(first + .8); end = time.time() + 40 + first
        while time.time() < end:
            a = fb.get(s.f, T + 'tee_auto_ok.txt')
            if a and a != s.old and b'done ' in a: s.old = a; return a.decode('latin1')
            time.sleep(1)
        raise RuntimeError('no answer: %r' % (a or b'')[-300:])
    @staticmethod
    def code(D): import cload; b, y = cload.build([W + 'c/fb.S', W + 'c/fb2.c'], AT, ('DATA=%#xu' % D,), 'fb2'); assert len(b) < 0x1000; return b, y
    def pack(s, kinds, V):
        """kinds = [Kind], V = [(kind number, parent units or None, units, end)] -> blocks, or None when it does not fit"""
        U = {}; num = lambda L: [U.setdefault(u, len(U)) for u in L]; free = [list(r) for r in s.rooms]; B = [[r[0], bytearray()] for r in free]; at = {}
        def put(L):
            b = struct.pack('>%dH' % len(L), *L)
            if b in at: return at[b]
            for (x, e), q in zip(free, B):
                if q[0] + len(q[1]) + len(b) <= e: a = q[0] + len(q[1]); q[1] += b; at[b] = a; return a
            return None
        P = []; L = []; par = {}; PA = free[0][0]; B[0][0] = PA + 20 * len(V) + 15 & ~15
        if B[0][0] > free[0][1]: s.fill = 'programs'; return None
        for k, p, u, end in V:
            n = num(u)
            if p is not None:
                key = id(p)
                if key not in par: q = num(p); par[key] = (q, put(q))
                q, qa = par[key]; m = min(len(q), len(n)); a = 0
                while a < m and q[a] == n[a]: a += 1
                c = 0
                while c < m - a and q[-1 - c] == n[-1 - c]: c += 1
            else: a = c = 0; q = []; qa = 0
            mid = n[a:len(n) - c]; x = put(mid) if mid else 0
            if x is None or qa is None: return None
            L.append(len(P) << 16 | end); P.append(struct.pack('>5I', k << 16 | len(mid), qa, a << 16 | c, x, qa + 2 * (len(q) - c)))
        n = len(L); o = 128 + 16 * len(kinds); un = o + 4 * n + 15 & ~15; D = s.D
        s.fill = (un, len(U), sum(len(q[1]) for q in B), len(P))
        if D + un + 16 * len(U) > s.end or len(U) > 65535: return None
        h = struct.pack('>22I', 0, 0, n, K, SLOT, SX << 16, SY << 16 | 270, 960 << 16, 720 << 16, PLACE, SIZE, PLACES, 0, D + o, PA, D + un, 0, 0, 64 * K + 120, 0x00040004, 0x03c002d0, D + 128)
        b = (h.ljust(128, b'\0') + b''.join(struct.pack('>4I', *k) for k in kinds) + struct.pack('>%dI' % n, *L)).ljust(un, b'\0') + b''.join(U); return [(D, b), (PA, b''.join(P))] + [(q[0], bytes(q[1]) + bytes(-len(q[1]) % 4)) for q in B if q[1]]
    def measure(s, kinds, V):
        """-> [ms] of every entry of V (order is mixed by the caller; V[0] fills the first place of every picture)"""
        n = len(V) - 1; pics = (n + K - 2) // (K - 1); assert pics * (K + 1) <= SLOTS, pics; M = []
        for i in range(pics): M += [V[0]] + [V[1 + i * (K - 1) + j] if 1 + i * (K - 1) + j < len(V) else V[0] for j in range(K - 1)]
        B = s.pack(kinds, M)
        if B is None: return None
        T = fb.T; t = time.time(); s.t['bytes'] += sum(len(b) for a, b in B)
        if FAKE: fb.ldfile.load(s.f, B); c = ''
        else: import io; s.f.storbinary('STOR ' + T + 'tee_load.bin', io.BytesIO(fb.ldfile.pack(fb.ldfile.guard(B)))); c = 'load; '
        w = int(pics * s.per * 1.03 + 120); c += 'w32 %x 1; wait %d' % (s.D, w); s.t['up'] += time.time() - t; t = time.time()
        for r in range(12):
            a = s.talk(c + '; snap %x 80 %x %x' % (s.D, s.rep + 16 * SLOT, 16 * pics * (K + 1)), w / 1000 + .5); assert 'snap ok' in a, a[-300:]; assert FAKE or r or ' 0 bad' in a, a[-400:]
            d = fb.get(s.f, T + 'tee_dump.bin') if FAKE else (time.sleep(.9), fb.get(s.f, T + 'tee_dump.bin', 1))[1]; h = struct.unpack_from('>22I', d, 72); assert struct.unpack_from('>2I', d, 64) == (s.D, 128)
            if h[1] >= len(M): break
            w = 1500; c = 'wait 1500'
        assert h[1] == len(M) and h[16] == pics, 'not finished: %s' % (h,); x = struct.unpack_from('>%dQ' % (2 * pics * (K + 1)), d, 64 + 8 + 128 + 8)[::2]; s.t['run'] += time.time() - t; s.per = (x[-1] - x[0]) / 1e6 / max(1, pics - 1) if pics > 1 else s.per; O = []; s.first = []
        for i in range(pics): q = [(x[i * (K + 1) + k + 1] - x[i * (K + 1) + k]) / 1e6 for k in range(K)]; O += q[1:]; s.first.append(q[0])
        return O[:n]
class Direct:
    """FBFAKE=2: no pictures, the made-up chip gives the time at once (to see how well the search works)"""
    def __init__(s): import fbfake; s.c = fbfake.cycles; s.t = collections.Counter(); s.first = []; s.memo = {}; s.q = Quick.__new__(Quick); s.q.rooms = [CODEROOM, (0x141ee80, 0x1429060), (0x12bd500, 0x12c71f0), (0x13a6080, 0x13afa40), (0x1326400, 0x132b9c0)]; s.q.D, s.q.end = 0x1362d00, 0x137da40
    def measure(s, kinds, V):
        if s.q.pack(kinds, V + V[:len(V) // 7]) is None: return None
        O = []; s.t['sent'] += len(V)
        for k, p, u, end in V[1:]:
            b = b''.join(u); b = b[:16 * end] + struct.pack('>I', struct.unpack_from('>I', b, 16 * end)[0] | END) + b[16 * end + 4:]; O.append(.0144 * s.c(b) + .001 + random.gauss(0, .0016))
        return O
    def close(s): print(s.t)
class Fam:
    """one start program and everything that calculates the same"""
    def __init__(s, t, no, b, ctl): s.t, s.no, s.ctl = t, no, ctl; s.pop = []; s.seen = {hash(b)}; s.best = None; s.start = b
class E:
    __slots__ = 'b u end v par a c regs no'.split()
    def __init__(s, b, regs, par=None): s.b = b; s.u, s.end = units(b); s.v = []; s.par = par; s.regs = regs
    def m(s): return sum(s.v) / len(s.v) if s.v else 1e9
    def score(s): return s.m() + .25 / len(s.v) if s.v else 1e9
def window(p, q):
    """first differing unit and number of equal units at the end (programs as marked bytes)"""
    n = min(len(p), len(q)) // 16; a = 0
    while a < n and p[16 * a:16 * a + 16] == q[16 * a:16 * a + 16]: a += 1
    c = 0
    while c < n - a and p[len(p) - 16 * c - 16:len(p) - 16 * c] == q[len(q) - 16 * c - 16:len(q) - 16 * c]: c += 1
    return a, c
def merge(p, L):
    """parent p, L = [(a, c, child)] with separate windows -> bytes"""
    o = b''; at = 0
    for a, c, q in sorted(L, key=lambda x: x[0]): o += p[16 * at:16 * a] + q[16 * a:len(q) - 16 * c]; at = len(p) // 16 - c
    return o + p[16 * at:]
def world(n=14):
    """start programs of the dearest world programs: the game's own, without useless instructions, fpopt's"""
    S = fb.sets('p1', 't1', 'o1'); N, cost = top(40); O = collections.OrderedDict((k, []) for k in N[:n] if k != '84eaf22a'); H = {}
    for s in ('p1', 't1', 'o1'):
        for p in S[s][1:]:
            k = p.name.split('#')[1][:8]
            if k in O and p.ctl >> 24 <= 8 + (k == '38c058f5'): O[k].append((p.name, p.raw, p)); H[k] = p
    return [(k, [(t, b) for t, b, p in v], (H[k].ctl & 0xffffff, H[k].mask, H[k].units, H[k].bits), -cost[k] / max(1, len(words(v[0][1])))) for k, v in O.items() if v]
PIX = pickle.load(open(W + 'x/weights.pkl', 'rb')) if os.path.exists(W + 'x/weights.pkl') else {}       # name -> ms of the picture per cycle
def load_file(f):
    if f.endswith('start_2330.pkl') and os.path.exists(W + 'x/judge.pkl'): f = W + 'x/judge.pkl'; print('taken instead: x/judge.pkl = exactly the programs of the measurement of 00:00 (best_0001.txt: game, v_game, v_thin, v_mine)')
    o = []; d = pickle.load(open(f, 'rb')); q = f[:-4] + '_info.pkl'; info = pickle.load(open(q, 'rb')) if os.path.exists(q) else {}
    if isinstance(d, dict): VOLS.update(d.get('vols', {}))
    if isinstance(d, dict):                                     # result of an earlier search: goes on from there (families of one program that were far behind stay out)
        for name, _, k, weight in d['jobs']:
            Q = sorted(d['best'][name[:40]], key=lambda x: x[0]); o.append((name, [(no, [b for m, n, b, r in q], om) for m, no, om, on, q in Q if m < Q[0][0] + 6], k, weight))
        return o
    for x in d:
        if isinstance(x[2], int): name, starts, ctl, head = x; weight = .0576; given = ctl & 0xff000000             # form of post/res/seeds.pkl: passes over the whole picture
        else: name, starts, head, weight = x; given = 0
        real = PIX.get(name.split('#')[-1]) if '#' in name and 'effect_' not in name else None                          # pixels of frame2 and frame3 (chain.py), the numbers of the old cost table stood at the wrong programs
        if real is not None: weight = real
        if real is not None and real < 5e-4 and len(d) > 4: print('left out, hardly any pixels in the two recorded pictures: %s (%.5f ms per cycle)' % (name, real)); continue
        if 'colour correction' in name: VOLS[name] = gen.VOL | 1 << 1                                                                # picture unit 1 is a cube of colours there (three coordinates)
        P = [Prog(name, b, head) for b in starts]; tell = [str(q[0]) for q in info.get(name, [])]; o.append((name, [('start %d' % i + (' short' if i < len(tell) and tell[i] not in ('game', 'thin') else ''), p.raw) for i, p in enumerate(P)], (P[0].ctl & 0xffffff | given, P[0].mask, P[0].units, P[0].bits), weight))
    return o
def jobs(what): what = what.replace('res/', W + 'res/') if what.startswith('res/') else what; only = os.environ.get('ONLY', ''); return [j for w in what.split(',') for j in (world() if w == 'world' else load_file(w)) if not only or any(o in j[0] for o in only.split(','))]      # ONLY=60c064b3,42543fa8: these programs
def main(what, secs, seed):
    R = random.Random(seed); J = jobs(what); tag = ('real_' if os.environ.get('REAL') else '') + '_'.join(os.path.basename(w).split('.')[0] for w in what.split(',')); G = gen.Gen(); ch = chain(); cu, ce = units(ch.raw); kinds = [(ch.ctl, ch.mask, ch.units, ch.bits)]; F = []; LOG = []; big = 0
    def kind(f, r):
        """number of the control words for a program of this family with r registers (at least 8 are declared anyway, more cost speed; passes over the whole picture have a number of their own)"""
        r = f.given or max(8, r); q = f.t, r
        if q not in KN: k = J[f.t][2]; KN[q] = len(kinds); kinds.append((k[0] & 0xffffff | r << 24, *k[1:]))
        return KN[q]
    KN = {}
    for t, (name, starts, k, weight) in enumerate(J):
        mine = []
        for no, (nm, b, *old) in enumerate(starts):
            more = b[1:] if isinstance(b, list) else []; b = b[0] if isinstance(b, list) else b
            i, r, n = G.add(b, k[0], VOLS.get(name, gen.VOL)); assert i >= 0, nm; e = E(b, r); e.no = nm
            f = next((f for f, j in mine if G.same(i, j)), None)
            if f: f.pop.append(e); f.seen.add(hash(b)); f.base = f.pop[:3]; continue                                                     # calculates the same as an earlier start program: one family
            f = Fam(t, nm, b, k[0]); f.given = k[0] >> 24; f.vol = VOLS.get(name, gen.VOL); f.weight = max(weight, 1e-4); f.name = name; f.pop = [e]; f.origin = e; f.old = old[0] if old else None; F.append(f); mine.append((f, i))
            f.short = 'short' if nm.endswith(('opt', 'short')) else 'exact'      # start 0 = the game's program, 1 = thin; fpopt's shorter calculations behind them are compared for themselves, they change single pixels
            for q in more: j, r, _ = G.add(q, k[0], VOLS.get(name, gen.VOL)); assert G.same(i, j); e = E(q, r); e.no = nm; f.pop.append(e); f.seen.add(hash(q))
            f.base = f.pop[:3]
    STARTS = [(f, e) for f in F for e in f.pop]
    print(len(J), 'programs,', len(F), 'families'); REAL = bool(os.environ.get('REAL')); B = real.Real(J) if REAL else Direct() if os.environ.get('FBFAKE') == '2' else Quick(); t0 = time.time(); gn = 0; tried = 0; NV = 160 if REAL else 2000; CAL = [14, 14, 39, 39, 64, 64]; cal = collections.defaultdict(list); wide = max(len(f.pop[0].u) for f in F)
    clock = lambda: (lambda x, y: ((y - x) / 50, x - (y - x) / 50 * 10))(med(cal[14]), med(cal[64])); med = lambda v: sorted(v)[len(v) // 2]
    SPL = []
    if REAL: B.KN = KN; F[:] = [f for f in F if f.t in B.tp]; STARTS[:] = [x for x in STARTS if x[0] in F]; print(len(F), 'families in the picture')
    def shoot(X):
        """X = [(fam, entry)]: every one is measured once more"""
        V = [(0, None, cu, e) for e in CAL] + ([(kind(f, e.regs), None, e.b, e.end) for f, e in X] if REAL else []) + [(kind(f, e.regs), (e.par if e.par in f.base else min(f.base, key=lambda p: len(e.b) // 16 - sum(window(p.b, e.b)))).u, e.u, e.end) for f, e in (() if REAL else X)]; o = list(range(len(V))); R.shuffle(o); t = B.measure(kinds, [(0, None, cu, 20)] + [V[i] for i in o])
        if t is None: SPL.append(1); print('split', len(X), getattr(B if hasattr(B, 'fill') else B.q, 'fill', '')) if os.environ.get('DEB') else 0; h = len(X) // 2; return shoot(X[:h]) and shoot(X[h:])                     # too much for one load: two loads
        for i, ms in zip(o, t):
            if i < len(CAL): cal[CAL[i]].append(ms)
        g, z = clock()
        for i, ms in zip(o, t):
            if i >= len(CAL): X[i - len(CAL)][1].v.append((ms - z) / g)
        return True
    def out(final=0):
        g, z = clock(); O = ['%s: %d s, %d generations, %d variants measured; one cycle = %.5f ms for %d pixels' % (time.strftime('%d.%m. %H:%M'), time.time() - t0, gn, tried, g, SX * SY)]; best = {}
        for f in F:
            q = sorted([e for e in f.pop if len(e.v) > 1] or f.pop, key=E.score)[:10]; best.setdefault(f.name[:40], []).append((q[0].m(), f.no, f.old or f.origin.m(), len(f.origin.v), [(e.m(), len(e.v), e.b, e.regs) for e in q]))
        for n, L in best.items():
            for m, no, om, on, q in sorted(L, key=lambda x: x[0]): sh = 'short' if no.endswith('short') else 'exact'; O.append('%-28s %-5s %-24s start %7.2f cycles (%d x)   best %7.2f (%d x, %d registers)   %+.2f' % (n.replace('techsetdef_', '').replace('.hlsl', '')[:28], sh, no[-24:], om, on, m, q[0][1], q[0][3], m - om))
        gain = {n: sum(f.weight * (min(e.m() for e in f.pop if len(e.v) > 1) - min(g.origin.m() for g in F if (g.t, g.short) == (f.t, f.short))) for f in F if f.short == n and min(e.m() for e in f.pop if len(e.v) > 1) == min(min(e.m() for e in g.pop if len(e.v) > 1) for g in F if (g.t, g.short) == (f.t, f.short))) for n in ('exact', 'short')}
        O.append('against the best start program, all programs together (ms of the picture): exact %.3f, short %.3f' % (gain['exact'], gain['short']))
        pickle.dump(dict(best=best, clock=(g, z), jobs=J, first=B.first, vols=VOLS), open(RES + 'search_%s.pkl' % tag, 'wb')); open(RES + 'search_%s.txt' % tag, 'w', newline='\n').write('\n'.join(O) + '\n'); pickle.dump(LOG, open(RES + 'search_%s_log.pkl' % tag, 'wb')) if final else 0; return O
    try:
        for _ in range(3 if REAL else 2): shoot([(f, e) for f in F for e in f.pop for _ in range(1 if REAL else 3)])
        g, z = clock(); O = ['start programs, cycles on the chip (6 measurements each; one cycle = %.5f ms for %d pixels), registers' % (g, SX * SY)]
        for t, j in enumerate(J): O.append('%-44s %.4f ms per cycle   ' % (j[0][-44:], j[3]) + '  '.join('%s %.2f (%d)' % (e.no.replace('start ', '#').split('#')[-1][-14:], e.m(), e.regs) for f, e in sorted(((f, e) for f, e in STARTS if f.t == t), key=lambda x: [n for n, *_ in j[1]].index(x[1].no))))
        print('\n'.join(O)); open(RES + 'starts_%s.txt' % tag, 'w', newline='\n').write('\n'.join(O) + '\n'); pickle.dump([(J[f.t][0], e.no, e.b, e.regs, e.v) for f, e in STARTS], open(RES + 'starts_%s.pkl' % tag, 'wb')); out(); last = time.time(); live = [f for f in F if f.weight >= min(LIGHT, max(f.weight for f in F))]
        while (time.time() - t0 < secs if os.environ.get('FBFAKE') != '2' else gn < secs) and not os.path.exists(W + 'res/STOP'):
            tg = time.time(); X = []; G.drop(0); idx = {}; tops = {}
            for f in live: tops[f] = min(e.score() for e in f.pop if e.v)
            most = 4 if gn < 4 else 3 if gn < 10 else 2 if gn < 25 else 1
            for n in {(f.t, f.short) for f in live}:                       # families far behind the best one of the same program are given up step by step
                L = sorted((f for f in live if (f.t, f.short) == n), key=tops.get); b = tops[L[0]]
                for i, f in enumerate(L):
                    if i and (i >= most or tops[f] > b + max(1., b * (.1 - .007 * gn))): live.remove(f)
            tot = sum(f.weight for f in live)
            for f in live:
                N = max(3 if REAL else 12, int(NV * (.5 / len(live) + .5 * f.weight / tot))); S = sorted((e for e in f.pop if e.v), key=E.score); b0 = S[0].score(); keep = [e for e in S if e.score() < b0 + .7][:10] or S[:1]; f.pop = S[:60]; X += [(f, e) for e in S[:5] if len(e.v) < 4 or R.random() < .03]; new = []
                byp = collections.defaultdict(list)                         # children of the last generation by their parent
                for e in f.pop:
                    if e.par is not None and e.a is not None: byp[id(e.par)].append(e)
                for L in sorted(byp.values(), key=lambda L: min(e.m() for e in L))[:4]:
                    p = L[0].par; pm = p.score(); good = sorted([e for e in L if e.m() < pm + .3], key=E.m)[:40]; j, _, _ = G.add(p.b, f.ctl, f.vol)
                    for r in range(6 if len(good) > 1 else 0):
                        Q = good[:] if r == 0 else R.sample(good, len(good)); Q = Q if r < 2 else [e for e in Q if e.m() < pm - .5 or R.random() < .5]; took = []
                        for e in Q:
                            if e.a < len(p.b) // 16 - e.c and all(e.a >= len(p.b) // 16 - c or len(p.b) // 16 - e.c <= a for a, c, _ in took): took.append((e.a, e.c, e.b))
                        if len(took) > 1:
                            b = merge(p.b, took)
                            if hash(b) in f.seen or len(b) > 16 * 286: continue
                            f.seen.add(hash(b)); i, rg, _ = G.add(b, f.ctl, f.vol)
                            if i >= 0 and rg <= (f.given or max(8, p.regs)) and G.same(i, j): new.append(E(b, rg, p)); new[-1].a = None
                            if i >= 0: G.drop(i)
                    G.drop(j)
                for e in new: X.append((f, e)); f.pop.append(e)
                N -= len(new); keep = S[:1] + R.sample(keep[1:], min(len(keep) - 1, 2)); w = [2. if e is S[0] else 1. for e in keep]; f.base = keep
                for p in keep:
                    n = int(max(6, N) * w[keep.index(p)] / sum(w)) + 1; i, _, _ = G.add(p.b, f.ctl, f.vol); assert i >= 0
                    for q in G.make(i, n, R.randrange(1 << 32), f.given or max(8, p.regs), KINDS, 270):
                        if q is None or hash(q[0]) in f.seen or len(q[0]) > 16 * 286: continue
                        f.seen.add(hash(q[0])); e = E(q[0], q[2], p); e.a, e.c = window(p.b, q[0]); X.append((f, e)); f.pop.append(e)
            tp = time.time() - tg; n = len(SPL); shoot(X); NV = max(100 if REAL else 300, int(NV * .85)) if len(SPL) > n else min(700 if REAL else 2400, NV * 21 // 20 + 1)
            gn += 1; tried += len(X); LOG.append(zlib.compress(pickle.dumps([(f.name, f.no, e.par.b if e.par else None, e.b, round(e.v[-1], 2)) for f, e in X if len(e.v) == 1 and (e.a is None or gn % 4 == 0)]), 1))
            if time.time() - last > 25 or FAKE: last = time.time(); o = out(); print(o[0], '| PC %.1f s, upload %.1f, run %.1f' % (tp, B.t['up'] / gn, B.t['run'] / gn), '%d per load' % (tried / (gn + len(SPL)))); print('   ' + '  '.join('%s %.1f>%.1f' % (n, min(f.origin.m() for f in F if f.name == n), min(tops.get(f, 1e9) for f in F if f.name == n)) for n in dict.fromkeys(f.name for f in F)))
        for r in range(4 if REAL else 6): shoot([(f, e) for f in F for e in [f.origin] + sorted((e for e in f.pop if e.v), key=E.score)[:10 if f in live else 2]])
        print('\n'.join(out(1)))
    finally: B.close(); G.close()
if __name__ == '__main__' and ARG and ARG[0] == 'list':
    for n, S, k, w in jobs(ARG[1]): print(n, 'weight %.4f' % w, k, [(t, len(b) // 16) for t, b in S])
elif __name__ == '__main__' and len(ARG) > 1: main(ARG[0], float(ARG[1]), int(ARG[2]) if len(ARG) > 2 else 1)
