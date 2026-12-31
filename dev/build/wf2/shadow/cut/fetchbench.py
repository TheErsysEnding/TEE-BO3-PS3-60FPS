"""fetchbench.py [rounds] [scene] [clock]: where does the time of the sun shadow maps really go? (console, about 1 minute, game in the pause menu; fetchbench.py check = everything offline; fetchbench.py list = the tests)
Uses the machinery of build/wf2/mem/cmdbench.py: own command list in free main memory, nothing of the game is changed, every register goes back at the end. Drawn are about 200 REAL draws that follow each other in the far sun map
(snapshot r20, only fixed models and world, with their real corners, matrices and lists), nothing visible, clipped to 8 x 8 pixels (= the part of step 8 that is NOT pixels, 1.27 of 1.50 ms), in different forms:
game = as the game has them | short = the lists of the part 'cut' (as in zm_t34s) | sorted = the same with corners of the same position merged and every triangle a neighbour of the last one |
packed = sorted, and the corners that are used lie one behind the other in the order of their use (bit for bit the same numbers) | world = corners as three finished world coordinates, no matrix per model, program of 4 instead of 9 instructions"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ['SNAP'] = 'r20'
import sys, struct, pickle, collections, re, json; A_ = sys.argv[1:]; sys.argv = ['x']; H = '@BO3@/build/wf2/shadow/cut/'
sys.path[:0] = [H, '@BO3@/build/wf2/mem', '@BO3@/build/wf2/shadow', '@BO3@/src']; import numpy as np
def make(ranges=3, per=70):
    """-> list of draws: constants, sides, whether the game sets the corner address, corners (raw 8 bytes) with their address, old list, new list with their addresses"""
    from cmpcut import run; P = H + 'run/out/'; m, D, _, _ = run(P + 'base33ref_24_0.bin', 24); m2, E, _, _ = run(P + 'base33n_24_109.bin', 24); j = 0; S = []
    for k, d in enumerate(D):
        e = None
        if j < len(E) and E[j][0] == d[0] and E[j][2] <= d[2]: e = E[j]; j += 1
        S.append((d, e, k == 0 or D[k - 1][4] != d[4]))
    print('draws of the far map', len(D), '->', len(E), 'matched', j); assert j == len(E)
    prog = collections.Counter(d[9] for d in D).most_common(1)[0][0]; n = len(S); O = []
    for r in range(ranges):
        a = n * (2 * r + 1) // (2 * ranges) - per // 2
        for d, e, new in S[a:a + per]:
            if d[9] != prog or d[3] is None or len(d[3]) % 3: continue
            I = d[3] + d[8]; lo, hi = int(I.min()), int(I.max()); ad = (d[4] & 0x7fffffff) + 8 * lo; raw = m.rd(0x30000000 + ad, 8 * (hi - lo + 1))
            O.append(dict(C=[d[5].get(k, 0) for k in range(4 * 376, 4 * 380)], S=[d[5].get(k, 0) for k in range(4 * 392, 4 * 393)], V=[d[5][k] for k in range(4 * 372, 4 * 376)], cull=d[6], new=new or not O, ad=ad, raw=raw, old=(I - lo).astype(np.int64), oa=d[1] & 0x7f, short=(e[3] + e[8] - lo).astype(np.int64) if e else None, kept=e is not None and e[2] == d[2]))
    print('sample: %d draws, %d triangles, short %d, corners in the arrays %d' % (len(O), sum(len(o['old']) for o in O) // 3, sum(len(o['short']) for o in O if o['short'] is not None) // 3, sum(len(o['raw']) for o in O) // 8)); pickle.dump(dict(O=O, all=len(D)), open(H + 'run/fetch.pkl', 'wb')); return O
def pack(O):
    """the data blocks and per variant and draw (first corner is part of the index numbers): dict name -> list of (index offset in bytes, count) ; everything uses ONE corner address"""
    from feat import chain; V = bytearray(); X = bytearray(); X += struct.pack('>6H', 0, 1, 2, 0, 1, 2).ljust(128, b'\0'); R = collections.defaultdict(list); F = lambda q: np.frombuffer(np.array(q, '>u4').tobytes(), '>f4').astype(np.float32); seen = {}
    def put(I, al=0, mod=16):
        while len(X) % mod != al % mod: X.append(0)
        o = len(X); assert I.max() < 65536; X.extend(I.astype('>u2').tobytes()); return o, len(I)
    def order(raw, I, merge=True, sort=True):
        """-> triangles in the better order, numbers = first corner with the same position"""
        u, c = np.unique(I, return_inverse=True); p = np.frombuffer(raw, '>u8')[u]
        if merge: _, f, inv = np.unique(p, return_index=True, return_inverse=True); c = f[inv][c]
        return u[c.reshape(-1, 3)[chain(c, len(u))].reshape(-1) if sort else c]
    for o in O:                                                                         # the corners as they lie in the game (same place inside of a memory line)
        if (o['ad'], len(o['raw'])) in seen: o['o'] = seen[o['ad'], len(o['raw'])]; continue
        while len(V) % 128 != o['ad'] % 128: V += b'\0' * 8
        o['o'] = seen[o['ad'], len(o['raw'])] = len(V); V += o['raw']
    none = (0, 0)
    for o in O: R['game'].append(put(o['old'] + o['o'] // 8, o['oa'], 128))
    for o in O: R['game sorted'].append(put(order(o['raw'], o['old']) + o['o'] // 8, o['oa'], 128))
    for o in O: R['short'].append(none if o['short'] is None else put(o['short'] + o['o'] // 8))
    for o in O: R['short sorted'].append(none if o['short'] is None else put(order(o['raw'], o['short']) + o['o'] // 8))
    def packed(name, merge, sort, world=0):
        b0 = None
        for o in O:
            if o['short'] is None: R[name].append(none); continue
            I = order(o['raw'], o['short'], merge, sort); _, f, inv = np.unique(I, return_index=True, return_inverse=True); r = np.argsort(np.argsort(f)); N = r[inv].astype(np.int64); u = I[np.sort(f)]; p = np.frombuffer(o['raw'], '>i2').reshape(-1, 4)[u]
            if world:
                if b0 is None:
                    while len(V) % 128: V.append(0)
                    b0 = len(V)
                q = p[:, :3].astype(np.float32); s = F(o['S']); c = F(o['C']).reshape(4, 4); q = q * s[3] + s[:3]; W = q[:, 1:2] * c[1, :3]; W = q[:, :1] * c[0, :3] + W; W = q[:, 2:3] * c[2, :3] + W; W = c[3, :3] + W; k = (len(V) - b0) // 12; V.extend(W.astype('>f4').tobytes()); R[name].append(put(N + k))
            else:
                while len(V) % 16: V.append(0)
                k = len(V) // 8; V.extend(p.astype('>i2').tobytes()); R[name].append(put(N + k))
        return b0
    packed('packed kept order', 0, 0); packed('packed', 1, 1); b0 = packed('world', 1, 1, 1)
    L = [(o, n) for o, n in R['world'] if n]; R['world one list'] = [put(np.concatenate([np.frombuffer(X[o:o + 2 * n], '>u2') for o, n in L]).astype(np.int64))]
    return bytes(V), bytes(X), R, b0
def setup():
    import cmdbench as C; q = pickle.load(open(H + 'run/fetch.pkl', 'rb')); O = q['O']; V, X, R, b0 = pack(O); C.LEND = C.VTX = 0x391d8000; C.IDX = 0x39220000; C.VTXC = C.COL; C.IDXC = C.COL + 0x80000; C.FPC = 0xcdf00000; C.CEND = 0xcdf01000; TRI = len(V) + 127 & ~127
    # the triangle of cmdbench's own two reports lies behind the corners; its place there is fixed (va(0x42000)), so the data goes around it
    if len(V) > 0x42000: raise SystemExit('corners do not fit in front of 42000: %x' % len(V))
    C.VDATA = V.ljust(0x42000, b'\0') + struct.pack('>12h', -16000, -16000, 8192, 16384, -16000, 0, 8192, 16384, 0, -16000, 8192, 16384); C.IDATA = X; assert len(X) <= C.MEND - 0x400 - C.IDX and len(C.VDATA) <= C.IDX - C.VTX, (hex(len(X)), hex(len(C.VDATA)))
    a9 = ['MAD R0.xyz, v.pos.xyzx, c[264].w, c[264].xyzx', 'MUL R1, R0.y, c[261]', 'MAD R1, R0.x, c[260], R1', 'MAD R0, R0.z, c[262], R1', 'ADD R0, c[263], R0', 'MUL R1, R0.y, c[257]', 'MAD R1, R0.x, c[256], R1', 'MAD R1, R0.z, c[258], R1', 'MAD HPOS, R0.w, c[259], R1']
    a4 = ['MUL R1, v.pos.y, c[257]', 'MAD R1, v.pos.x, c[256], R1', 'MAD R1, v.pos.z, c[258], R1', 'MAD HPOS, v.pos.w, c[259], R1']
    for n, a in (('nine', a9), ('four', a4)): C.VP[n] = C.block(C.finish([C.assemble(t) for t in a]), 1, {})
    fl = C.fl; T = C.T; T.clear(); N = len(O)
    def state(q, prog, fmt=C.S8, off=0, chip=0):
        q.m(0x8c0, 8 << 16, 8 << 16); q.m(0xa00, 1024 << 16, 1024 << 16)
        for _ in range(2): q.m(0xa20, fl(512), fl(512), 0, 0, fl(512), fl(-512), 0x3f800000, 0)
        q.vp(prog); q.m(0x1efc, 256, *O[0]['V']); q.m(0x1740, fmt); q.m(0x1680, C.va(off, chip)); q.m(0x1714, 0); C.ix(q, 0, chip); q.m(0x183c, 1 if O[0]['cull'] else 0)
    def draws(name, addr=1, const=1, chip=0, one=0, tiny=0, small=None, off=0, inv=1, pick=None):
        """the commands of the draws: addr = corner address when the game sets it, invalidate and index address per draw; const = matrix and scale when they change; one = everything in one BEGIN .. END; small = list for the draws with fewer than 64 indices"""
        def g(q):
            c = s = None; cu = O[0]['cull']
            if one: q.m(0x1808, 5)
            for k, o in enumerate(O):
                if pick and not pick(o): continue
                p, n = R[small if small and len(o['old']) < 64 else name][k]
                if const:
                    if o['C'] != c: c = o['C']; q.m(0x1efc, 260, *c)
                    if o['S'] != s: s = o['S']; q.m(0x1efc, 264, *s)
                if not n: continue
                if not one and o['cull'] != cu: cu = o['cull']; q.m(0x183c, 1 if cu else 0)
                if tiny: n = 3
                if addr:
                    if o['new']: q.m(0x1680, C.va(off, chip))
                    if inv: q.m(0x1714, 0)
                    C.ix(q, p, chip); f = 0
                else: f = p // 2
                if one:
                    while n: z = min(n, 256); q.ni(0x1824, [z - 1 << 24 | f]); f += z; n -= z
                else: q.draw(n, f)
            if one: q.m(0x1808, 0)
        return g
    def t(name, *a, prog='nine', fmt=C.S8, off=0, ref='short lists', **k): C.test(name, N, draws(*a, off=off, **k), ref if name != ref else None, pre=lambda q: state(q, prog, fmt, off, k.get('chip', 0)))
    C.test('empty', 1, lambda q: None); w = dict(prog='four', fmt=0xc32, off=b0, const=0)
    t('short lists', 'short'); t('lists of the game', 'game'); t('lists of the game, merged and sorted', 'game sorted'); t('short, merged and sorted', 'short sorted'); t('short, no invalidate', 'short', inv=0); t('short, program of 4', 'short', prog='four')
    t('commands of the short lists, 1 triangle each', 'short', tiny=1); t('packed, order kept', 'packed kept order'); t('packed', 'packed'); t('packed, one address for all', 'packed', addr=0); t('packed, in the chip', 'packed', chip=1); t('packed, one address, in the chip', 'packed', addr=0, chip=1)
    t('packed, one address, 1 triangle each', 'packed', addr=0, tiny=1); t('packed from 64 indices on, rest short', 'packed', small='short')
    t('world, draw by draw', 'world', addr=0, **w); t('world, one BEGIN', 'world', addr=0, one=1, **w); t('world, one BEGIN, in the chip', 'world', addr=0, one=1, chip=1, **w)
    def both(q, form, prog, fmt, base, **k): draws('short', pick=lambda o: len(o['old']) < 64)(q); q.vp(prog); q.m(0x1740, fmt); q.m(0x1680, C.va(base)); q.m(0x1714, 0); C.ix(q, 0); draws(form, pick=lambda o: len(o['old']) >= 64, addr=0, **k)(q)
    C.test('world from 64 on in one BEGIN, rest short', N, lambda q: both(q, 'world', 'four', 0xc32, b0, one=1, const=0), 'short lists', pre=lambda q: state(q, 'nine')); C.test('packed from 64 on, one address, rest short', N, lambda q: both(q, 'packed', 'nine', C.S8, 0), 'short lists', pre=lambda q: state(q, 'nine'))
    C.test('only the draws below 64, short', N, draws('short', pick=lambda o: len(o['old']) < 64), 'short lists', pre=lambda q: state(q, 'nine')); C.test('only the draws from 64 on, short', N, draws('short', pick=lambda o: len(o['old']) >= 64), 'short lists', pre=lambda q: state(q, 'nine'))
    C.test('world, one list', N, lambda q: q.draw(R['world one list'][0][1], R['world one list'][0][0] // 2), 'short lists', pre=lambda q: state(q, 'four', 0xc32, b0)); C.test('short lists, again', N, draws('short'), 'short lists', pre=lambda q: state(q, 'nine')); return C, O, R, q['all']
PROG = {}; MODELS = ('NN', 'TT', 'NT', 'TN', 'FN', 'FT')        # how the chip could round a product and a sum: N nearest, T cut off, FN / FT: only once at the end
def rnd(x, how):
    t = x.astype(np.float32)
    if how == 'T': a = np.abs(t.astype(np.float64)) > np.abs(x); t[a] = np.nextafter(t[a], np.float32(0))
    return t
def steps(pos, S, C, md):
    """the first five instructions of the game's program for corners with their own constants (S n x 4, C n x 4 x 4): list of n x 3 results"""
    D = np.float64; a, b = md; one = a == 'F'
    def mad(x, y, z): p = x.astype(D) * y.astype(D); return rnd(p + z.astype(D), b) if one else rnd(rnd(p, a).astype(D) + z.astype(D), b)
    p = mad(pos, S[:, 3:4], S[:, :3]); r1 = rnd(p[:, 1:2].astype(D) * C[:, 1, :3].astype(D), b if one else a); r2 = mad(p[:, :1], C[:, 0, :3], r1); r3 = mad(p[:, 2:3], C[:, 2, :3], r2); return [p, r1, r2, r3, rnd(C[:, 3, :3].astype(D) + r3.astype(D), b)]
def setup_arith(per=6):
    """can the numbers be calculated beforehand? Every corner is one point; the program does the first 1..5 instructions of the game, compares with the number calculated here and shows the point only when they differ. The chip counts the pixels"""
    import cmdbench as C; O = pickle.load(open(H + 'run/fetch.pkl', 'rb'))['O']; F = lambda q: np.frombuffer(np.array(q, '>u4').tobytes(), '>f4').astype(np.float32); g = np.random.default_rng(1); P = []; CC = []; SS = []; G = []; done = set()
    for o in O[::2]:
        u = np.unique(o['old']); p = np.frombuffer(o['raw'], '>i2').reshape(-1, 4)[u]; k = g.permutation(len(u))[:per]; n0 = len(P); G.append((o, n0, len(k)))
        for i in k: P.append(p[i]); CC.append(F(o['C']).reshape(4, 4)); SS.append(F(o['S']))
    P = np.array(P); CC = np.array(CC); SS = np.array(SS); n = len(P); V = bytearray(P.astype('>i2').tobytes()); X = np.arange(n).astype('>u2').tobytes(); T = C.T; T.clear(); C.LEND = C.VTX = 0x391cc000; C.IDX = 0x39220000; C.VTXC = C.COL; C.IDXC = C.COL + 0x80000; C.FPC = 0xcdf00000; C.CEND = 0xcdf01000; Q = {}
    for md in MODELS:
        for s, r in enumerate(steps(P[:, :3].astype(np.float32), SS, CC, md)): Q[s, md] = r
    a9 = ['MAD R0.xyz, v.pos.xyzx, c[264].w, c[264].xyzx', 'MUL R1, R0.y, c[261]', 'MAD R1, R0.x, c[260], R1', 'MAD R0, R0.z, c[262], R1', 'ADD R0, c[263], R0']; C.test('empty', 1, lambda q: None); names = []
    for s in range(5): code = C.finish([C.assemble(t) for t in a9[:s + 1] + ['SNE R2.xyz, R%d.xyzx, v.t0.xyzx' % (1 if s in (1, 2) else 0), 'DP3 R2.x, R2.xyzx, R2.xyzx', 'SGE R3.x, R2.x, c[265].x', 'MUL R3, R3.x, c[266]', 'ADD HPOS, c[267], R3']]); PROG[s] = code; C.VP['a%d' % s] = C.block(code, 0x101, {})
    pools = {}
    def add(name, s, val):
        b = val.astype('>f4').tobytes()
        if b not in pools: pools[b] = len(V); V.extend(b)
        off = pools[b]
        def body(q):
            q.m(0x17c8, 1); c = sc = None
            for o, a, k in G:
                if o['C'] != c: c = o['C']; q.m(0x1efc, 260, *c)
                if o['S'] != sc: sc = o['S']; q.m(0x1efc, 264, *sc)
                q.m(0x1808, 1); q.ni(0x1824, [k - 1 << 24 | a]); q.m(0x1808, 0)
            q.m(0x1760, 2)
        def pre(q): q.vp('a%d' % s); fl = C.fl; q.m(0x1efc, 265, fl(.5), 0, 0, 0, fl(-4.9), 0, 0, 0, fl(5), fl(.1), fl(.5), fl(1)); q.m(0x1760, 0xc32); q.m(0x16a0, C.va(off)); q.m(0x1680, C.va(0)); q.m(0x1714, 0); C.ix(q, 0)
        C.test(name, 1, body, None, pre); names.append((name, s))
    add('control: last bit wrong on purpose', 4, np.nextafter(Q[4, 'NN'], np.float32(1e9)))
    for s in range(5):
        for md in MODELS: add('after instruction %d, %s' % (s + 1, md), s, Q[s, md])
    assert len(V) <= 0x42000, hex(len(V)); C.VDATA = bytes(V).ljust(0x42000, b'\0') + struct.pack('>12h', -16000, -16000, 8192, 16384, -16000, 0, 8192, 16384, 0, -16000, 8192, 16384); C.IDATA = X.ljust(len(X) + 3 & ~3, b'\0').ljust(0x400, b'\0'); return C, n, Q, dict(P=P, C=CC, S=SS)
def arith_offline(C, n, Q, W):
    """the same programs in the simulator of the vertex programs (rounds NN): must count 0 for NN, all for the control"""
    import vpx; r = {}; K = np.zeros((n, 512, 4), np.float32); K[:, 260:264] = W['C']; K[:, 264] = W['S']; K[:, 265] = .5, 0, 0, 0; K[:, 266] = -4.9, 0, 0, 0; K[:, 267] = 5, .1, .5, 1; pos = W['P'].astype(np.float32)
    for md in MODELS + ('control',):
        r[md] = []
        for s in range(5) if md != 'control' else (4,):
            t = np.ones((n, 4), np.float32); t[:, :3] = Q[s, md] if md != 'control' else np.nextafter(Q[4, 'NN'], np.float32(1e9)); o = vpx.run(PROG[s], {0: pos, 8: t}, K)[0]; h = next(v for k, v in o.items() if k in (0, 'HPOS')); r[md].append(int((np.abs(h[:, 0]) <= 1).sum()))
    print('offline (simulator of the vertex programs, which rounds like NN): points shown after instruction 1..5, of %d corners:' % n, r); assert r['NN'] == [0] * 5 and r['control'] == [n]
def info(C, O, R):
    from lines import miss
    for n, L in R.items():
        T = K = f = 0; X = C.IDATA
        for o, k in L:
            if not k: continue
            I = np.frombuffer(X[o:o + 2 * k], '>u2').astype(np.int64); M = miss(I, 22); K += k; T += len(M); f += len(np.unique((M * (12 if n.startswith('world') else 8)) // 64))
        print('  %-20s draws %4d indices %6d transforms %6d lines of 64 bytes %6d' % (n, sum(k > 0 for _, k in L), K, T, f))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
    if A_ and A_[0] == 'make': make(*[int(x) for x in A_[1:]]); sys.exit()
    def guard(C):
        """the chip memory from TEXA to CEND is written and wiped by the test: look at 16 bytes in every 64 KB first; and show what lies at cdf7a000 (not empty since the restart of the game at 01:39, zero in all recordings; the test stays away from it now)"""
        P = list(range(C.TEXA, C.CEND, 0x10000)); t = ''.join(send(f, '; '.join('r32 %x 4' % a for a in P[i:i + 18]), 14, 1) for i in range(0, len(P), 18)); bad = [hex(a) for a in P if '%08x: 00000000 00000000 00000000 00000000' % a not in t]
        print('foreign data at cdf7a000 (only read):'); print(send(f, 'r32 cdf79ff0 24; r32 cdf7a400 4; r32 cdf7b000 4; r32 cdf7c000 4; r32 cdf7e000 4; r32 cdf7fff0 8', 12, 1).strip()[:1400]); assert not bad, 'not empty: %s ; nothing was changed (the word force does not help here: nobody knows whose data it is)' % bad; print('%d places from %x to %x are empty' % (len(P), C.TEXA, C.CEND))
    def arith(run=None):
        C, n, Q, W = setup_arith(); w = C.build(); print('\nrounding test: %d corners of %d draws, %d tests, %d bytes of commands, corners %x' % (n, 105, len(C.T), 4 * len(w), len(C.VDATA)))
        if run is None: arith_offline(C, n, Q, W); return C
        guard(C); out = []; res = C.run(lambda *a, **k: out.append(send(*a, **k)) or out[-1], *run); rep = int(re.search(r'base \d+ reports ([0-9a-f]+)', '\n'.join(out))[1], 16) + 16 * C.STAMP; L = [x for x in out if re.search(r'%08x:(?: [0-9a-f]{8}){20,}' % rep, x)]; v = [int(z, 16) for z in re.search(r'%08x:((?: [0-9a-f]{8})+)' % rep, L[-1])[1].split()]
        N = {t[0]: v[4 * (2 * k + 1) + 2] for k, t in enumerate(C.T)}; print('corners whose number the chip calculates differently (of %d; control must be all of them): control %d' % (n, N['control: last bit wrong on purpose'])); print('%-22s' % 'product / sum' + ''.join('%8s' % m for m in MODELS))
        for s in range(5): print('after instruction %d    ' % (s + 1) + ''.join('%8d' % N['after instruction %d, %s' % (s + 1, m)] for m in MODELS))
        json.dump(N, open(H + 'arith.json', 'w', newline='\n'), indent=0); return C
    C, O, R, alln = setup(); w = C.build(); print('%d draws of %d of the far map, %d tests, %d bytes of commands, corners %x, indices %x' % (len(O), alln, len(C.T), 4 * len(w), len(C.VDATA), len(C.IDATA)))
    if A_ and A_[0] == 'list': info(C, O, R); [print('%-46s n %4d  compared with %s' % t[:3]) for t in C.T]; arith(); sys.exit()
    if A_ and A_[0] == 'check': import cmdcheck; cmdcheck.check(C); C = arith(); cmdcheck.check(C); sys.exit()        # the one draw (number 1, a clear in front of the first program) that differs in 8e4 / 1d60 / 1ef8 differs in cmdbench too
    from remote import send; import ps3, ldfile; f = ps3.ftp(); force = 'force' in A_; only = 'arith' in A_; A_ = [a for a in A_ if a not in ('force', 'arith')]
    if only:                                   # fetchbench.py arith 3 0: only the rounding test
        try: arith((f, ldfile.load, int(A_[0]) if A_ else 3, int(A_[1]) if len(A_) > 1 else 0, force))
        finally: f.quit()
        sys.exit()
    guard(C)
    try: res = C.run(send, f, ldfile.load, int(A_[0]) if A_ else 12, int(A_[1]) if len(A_) > 1 else 0, force)
    finally: f.quit()
    clock = float(A_[2]) if len(A_) > 2 else 500; C.table(res, clock); json.dump({t[0]: v for t, v in zip(C.T, res)}, open(H + 'fetchbench_%d.json' % clock, 'w', newline='\n'), indent=0)
    med = lambda v: sorted(v)[len(v) // 2]; e = med(res[0]); print('\nfor all %d draws of the far map (this sample x %.1f):' % (alln, alln / len(O)))
    for t, v in zip(C.T[1:], res[1:]): print('  %-46s %6.3f ms' % (t[0], (med(v) - e) * alln / len(O) / 1e6))
    f = ps3.ftp()
    try: arith((f, ldfile.load, 3, int(A_[1]) if len(A_) > 1 else 0, force))
    finally: f.quit()
