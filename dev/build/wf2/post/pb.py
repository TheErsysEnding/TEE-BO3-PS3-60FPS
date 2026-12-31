"""pb.py: test bench of the agent post for the full-screen programs, in the paused horde scene (like src/fpbench.py, version 19 installed)
  python build/wf2/post/pb.py passes [rounds]          exact time of each of the passes of the post-processing (time stamps of the chip before and behind every draw)
  python build/wf2/post/pb.py SET[,SET] [rounds]       the same for other programs in the places of the depth copy (c31fcf40), the colour correction (c31dc980) and the edge smoothing (c31c7840)
  python build/wf2/post/pb.py search SECONDS           looks by itself for the fastest order and register use of the three programs (every variant calculates exactly the same); result in res/search.txt and res/search.pkl
  python build/wf2/post/pb.py proof SET[,SET]          pictures of the finished variants (memory of input and output of the passes) for the comparison bit by bit on the PC -> logs/snap/post/*.bin
  python build/wf2/post/pb.py list [SET ...]           offline: prints and checks the programs
Everything is put back at the end. The picture is wrong only while a program is tested that is wrong on purpose. Results also go to build/wf2/post/res/<set>.json"""
import sys, struct, time, json, os, re, random, pickle, zlib; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from fx import *; import pbsets
from pbsets import FX, CC, FZ, LEN, HEAD
AT = 0xd40000; TAB = AT + 0x400; H = '@BO3@/build/wf2/post/'; NG = 48
SITES = [0x3d5218, 0x3d52a8, 0x3d5338, 0x3d53d4, 0x3d5470, 0x3d5504, 0x3d5598, 0x3d562c, 0x3d56c8, 0x3d577c, 0x3d5808, 0x3d488c, 0x3d5904, 0x3d5a50, 0x3d5ccc, 0x3d5d70, 0x3d5f68]
NAME = ['1 copy 320x360', '2 copy 320x180', '3 gauss 320x180', '4 bright 320x180', '5 4-tap 160x90', '6 4-tap 80x45', '7 blur h 80x45', '8 blur v 80x45', '9 combine 160x90', '10 blur h 160x90', '11 blur v 160x90', '12 colour cube', '13 colour correction', '13b without glow', '14a edge smoothing', '14b edge smoothing', '15 output']
bl = lambda a, t: 0x48000001 | (t - a) & 0x3fffffc
def blocks(V, P):
    """V = [(name, [(address, bytes)])]: variant 0 = the originals of all places. -> load blocks, code symbols"""
    import cload; b, y = cload.build([H + 'pb.S'], AT, (), 'postpb'); assert len(b) <= 0x400, len(b)
    b = bytearray(b.ljust(0x400, b'\0')); struct.pack_into('>II', b, y['pb_tab'] - AT, TAB, P); lists = []; data = b''; at0 = TAB + 4 * len(V); ln = [12 * len(w) + 4 for n, w in V]; dat = at0 + sum(ln); tab = []; pos = at0; seen = {}
    for (n, w), l in zip(V, ln):
        tab.append(pos); pos += l; q = b''
        for a, d in w:
            assert len(d) % 4 == 0 and a % 4 == 0
            if d not in seen: seen[d] = dat + len(data); data += d
            q += struct.pack('>3I', a, len(d) // 4, seen[d])
        lists.append(q + bytes(4))
    o = bytes(b) + struct.pack('>%dI' % len(V), *tab) + b''.join(lists) + data; assert len(o) < 0x20000, len(o); return o, y
def make(sets, V=None):
    """variants of the wanted sets; everything touched anywhere is restored by variant 0"""
    V = [x for s in sets for x in pbsets.SETS[s]()] if V is None else V; T = {}
    for n, w in V:
        for a, d in w:
            o = pbsets.orig(a, max(len(d), LEN.get(a, 0))); assert o is not None
            if a not in T or len(T[a]) < len(o): T[a] = o
    for a, o in T.items(): assert not any(a < b < a + len(o) for b in T), 'places overlap'
    return [('original', sorted(T.items()))] + V
med = lambda v: sorted(v)[len(v) // 2] if v else float('nan')
class Bench:
    """connection to the running game; go(V) loads the variants, measure([numbers]) -> [(passes {site: ms}, gaps, steps {23, 45: [ms]})]"""
    def __init__(s):
        os.environ.setdefault('BUILD', 'bo3zm19s'); m = __import__('fakebw' if os.environ.get('PBFAKE') else 'abw'); s.send = m.send; s.T = m.T; s.get = m.get; s.ldfile = __import__('fakebw' if os.environ.get('PBFAKE') else 'ldfile'); crowd = __import__('fakebw' if os.environ.get('PBFAKE') else 'crowd')
        f = s.f = m.ftp(); a = s.send(f, 'w32 %x 1f4; tp 857 -5331 128 0 0; wait 4000; tp 857 -5331 128 0 0; wait 300; pad 150 0008; wait 1500; gpu 1; wait 300; r32 19874e8 2' % crowd.total(), 40, 1.5, 6)
        m = re.search(r'base (\d+) reports ([0-9a-f]+)', a); s.base, s.rep = int(m[1]), int(m[2], 16); assert s.base and s.rep, a; s.P = s.base - 64; q = re.search(r'019874e8: ([0-9a-f]+)', a); assert int(q[1], 16) <= s.P, a; s.sites = False; s.Y = None
        for x, d in ((FZ, 16), (CC, 16), (FX, 16)): a = s.send(f, 'r32 %x 4' % x, 8, 1); assert pbsets.orig(x, 16).hex(' ', 4) in a, 'other program at %x: %s' % (x, a)
    def go(s, V):
        o, s.Y = blocks(V, s.P); B = [(AT, o)] + ([] if s.sites else [(x, struct.pack('>I', bl(x, s.Y['pb_e0'] + 8 * i))) for i, x in enumerate(SITES)]); s.ldfile.load(s.f, B); s.sites = True
    def set(s, i): return 'mcall %x %x' % (s.Y['pb_set'], i)
    def measure(s, N, wait=260, sites=None, part=6):
        rd = '; '.join('r32 %x' % (s.rep + 16 * (s.P + i) + 4) for i in range(34) if (i // 2 != 13 if sites is None else i // 2 in sites)); rs = '; '.join('r32 %x 6' % (s.rep + 16 * (s.base + q * 2 * NG + 2 * k)) for q in range(4) for k in ((23, 45) if sites is None else (23,))); R = []
        for j in range(0, len(N), part):
            G = N[j:j + part]; c = '; '.join('%s; wait %d; mark v; %s; %s' % (s.set(i), wait, rd, rs) for i in G); assert len(c) < 4000, len(c); a = s.send(s.f, c, 40, 1, len(G) * (wait + 40) / 1000); L = a.split('mark v')[1:]; assert len(L) == len(G), (len(L), len(G), a[-300:]); R += [s.parse(t) for t in L]
        return R
    def parse(s, t):
        W = {int(q[1], 16): [int(z, 16) for z in q[2].split()] for q in re.finditer(r'([0-9a-f]{8}):((?: [0-9a-f]{8})+)', t)}; r = {}; st = {}
        for i in range(17):
            u, v = W.get(s.rep + 16 * (s.P + 2 * i) + 4), W.get(s.rep + 16 * (s.P + 2 * i + 1) + 4)
            if u and v and (v[0] - u[0] & 0xffffffff) < 8000000 and u[0]: r[i] = (u[0], v[0])
        for k in (23, 45):
            for sl in range(4):
                w = W.get(s.rep + 16 * (s.base + sl * 2 * NG + 2 * k))
                if w and len(w) >= 6:
                    d = (w[4] << 32 | w[5]) - (w[0] << 32 | w[1])
                    if 1e4 < d < 2e7: st.setdefault(k, []).append(d / 1e6)
        return r, st
    def close(s):
        try:
            if s.Y: print(s.send(s.f, s.set(0) + '; wait 200', 15, 1.5).strip()[-60:])
            if s.sites: s.ldfile.load(s.f, [(x, struct.pack('>I', bl(x, 0x3db9a8))) for x in SITES])
        finally: print(s.send(s.f, 'gpu 0; wait 300; pad 150 0008; wait 500; where', 15, 1.5).strip()[-120:]); s.f.quit()
def rows(X):
    """[(passes, steps)] of one variant -> {site: (ms, gap before it, number)}"""
    row = {}
    for i in range(17):
        prev = {14: 12, 15: 12, 16: 15 if any(15 in r for r, _ in X) else 14}.get(i, i - 1); v = [(r[i][1] - r[i][0] & 0xffffffff) / 1e6 for r, _ in X if i in r]; g = [(r[i][0] - r[prev][1] & 0xffffffff) / 1e6 for r, _ in X if i in r and prev in r and (r[i][0] - r[prev][1] & 0xffffffff) < 8000000]
        if v: row[i] = (med(v), med(g) if g else 0., len(v))
    return row
def three(r, st):
    """ms of the three programs from one measurement"""
    d = lambda i: (r[i][1] - r[i][0] & 0xffffffff) / 1e6 if i in r else None; return {FX: d(15) or d(14), CC: d(12), FZ: med(st[23]) if st.get(23) else None}
def search(secs, seed=1):
    from ir import load, save, sem, mutate, regs, Bad
    R = random.Random(seed); T = {}; OUT = {FX: ('H', 0), CC: ('H', 0), FZ: ('R', 0)}; SEED = {FX: pbsets.FXS(), CC: pbsets.CCS(), FZ: pbsets.FZS()}; NM = {FX: 'edge smoothing', CC: 'colour correction', FZ: 'depth copy'}; pool = {}; seen = {}; LOG = []; t0 = time.time()
    for a in SEED:
        pool[a] = []
        for n, t in SEED[a].items():
            b = asm(t); p = load(b); assert save(p) == b or text(save(p)) == text(b), n; pool[a].append({'fam': n, 'p': p, 'b': b, 'want': sem(p, OUT[a], T), 'v': []}); seen[a, b] = 1
    B = Bench(); f0 = lambda a, b: (a, b.ljust(LEN[a], b'\0'))
    def run(L, reps=1, wait=130, hd=()):
        """L = [{place: entry}]: measures them all together, the times go into the entries"""
        for j in range(0, len(L), 56):
            Q = L[j:j + 56]; V = make([], [(str(i), [f0(a, e['b']) for a, e in x.items()] + list(hd)) for i, x in enumerate(Q)]); B.go(V)
            for r in range(reps):
                N = list(range(1, len(V))) if r % 2 == 0 else list(range(1, len(V)))[::-1]
                for i, (p, st) in zip(N, B.measure(N, wait, (12, 14, 15), 8)):
                    z = three(p, st)
                    for a, e in Q[i - 1].items():
                        if z[a]: e['v'].append(z[a]); LOG.append((a, e['b'], round(z[a], 4)))
    ms = lambda e: sum(e['v']) / len(e['v']) if e['v'] else 9.
    try:
        # 1. does the declared number of registers matter?  the originals with 2 .. 8 declared registers
        rg = {}
        for n in (2, 3, 4, 5, 6, 7, 8):
            x = {a: dict(pool[a][[e['fam'][:3] for e in pool[a]].index({FX: 'fxo', CC: 'cco', FZ: 'fzo'}[a])], v=[]) for a in pool}; run([x], 4, 200, [pbsets.head(a, max(n, regs(x[a]['p']))) for a in x])
            for a in x: rg.setdefault(a, {})[max(n, regs(x[a]['p']))] = ms(x[a])
        mx = {}
        for a in rg: lo = min(rg[a].values()); mx[a] = max(n for n, v in rg[a].items() if v < lo + .004); print('%-18s declared registers -> ms: %s   used from here on: %d' % (NM[a], '  '.join('%d: %.4f' % x for x in sorted(rg[a].items())), mx[a]))
        hd = [pbsets.head(a, mx[a]) for a in mx]
        # 2. all the hand written forms
        for i in range(max(len(v) for v in pool.values())): run([{a: v[i] for a, v in pool.items() if i < len(v)}], 3, 200, hd)
        for a in pool: print(NM[a]); [print('   %-40s %.4f ms  (%d instructions, %d registers)' % (e['fam'], ms(e), len(e['p']), regs(e['p']))) for e in sorted(pool[a], key=ms)]
        # 3. random changes, the best ones live on
        g = 0; ev = 0; last = time.time()
        while time.time() - t0 < secs:
            C = {}
            for a in pool:
                S = sorted(pool[a], key=ms); C[a] = []
                while len(C[a]) < 52:
                    e = S[min(len(S) - 1, int(R.expovariate(.45)))]; q = mutate(e['p'], R, mx[a], OUT[a], e['want'], T, tries=200)
                    b = save(q) if q else None
                    if b is None or (a, b) in seen: C[a].append(dict(S[0], v=[], p=S[0]['p'], again=S[0])) if R.random() < .02 else None; continue
                    if len(b) > LEN[a]: continue
                    seen[a, b] = 1; C[a].append({'fam': e['fam'], 'p': q, 'b': b, 'want': e['want'], 'v': []})
                C[a] = [dict(x, v=[], again=x) for x in S[:4]] + C[a]
            run([{a: C[a][i] for a in C} for i in range(56)], 1, 130, hd); ev += 56; g += 1
            for a in pool:
                for e in C[a]:
                    if 'again' in e: e['again']['v'] += e['v']
                    elif e['v']: pool[a].append(e)
                pool[a] = sorted(pool[a], key=ms)[:24]
            if time.time() - last > 30: last = time.time(); print('%4.0f s, %d tried: ' % (time.time() - t0, ev) + ', '.join('%s %.4f (%s)' % (NM[a], ms(pool[a][0]), pool[a][0]['fam'][:3]) for a in pool))
        # 4. the best ones once more, next to the original
        F = {}
        for a in pool: F[a] = [dict(e, v=[]) for e in [[x for x in [{'fam': n, 'b': asm(t), 'p': load(asm(t)), 'want': None} for n, t in SEED[a].items()] if x['fam'][:3] in ('fxo', 'cco', 'fzo') and 'TEX' not in x['fam']][0]] + pool[a][:11]]
        run([{a: F[a][i] for a in F if i < len(F[a])} for i in range(12)], 6, 200, hd); O = ['result of the search, %d variants of each program, %.0f s' % (ev, time.time() - t0)]
        for a in F:
            O.append('== %s: original %.4f ms' % (NM[a], ms(F[a][0]))); S = sorted(F[a][1:], key=ms)
            for e in S[:6]: O.append('   %.4f ms  %+.4f  (%.2f cycles less per pixel)  %d instructions, %d registers, from "%s"' % (ms(e), ms(e) - ms(F[a][0]), (ms(F[a][0]) - ms(e)) / .0576, len(e['p']), regs(e['p']), e['fam']))
            O += ['      ' + x for x in text(S[0]['b'])]
        print('\n'.join(O)); os.makedirs(H + 'res', exist_ok=True); open(H + 'res/search.txt', 'a', newline='\n').write(time.strftime('%d.%m. %H:%M\n') + '\n'.join(O) + '\n')
        open(H + 'res/search.pkl', 'wb').write(zlib.compress(pickle.dumps({'best': {a: [(ms(e), e['fam'], e['b']) for e in F[a]] for a in F}, 'regs': rg, 'mx': mx, 'log': LOG}), 9))
    finally: B.close()
if __name__ == '__main__' and A and A[0] == 'list':
    for s in A[1:] or list(pbsets.SETS):
        if s == '-v': continue
        for n, w in pbsets.SETS[s]():
            print('== %s: %s' % (s, n))
            for a, d in w:
                if a >= 0xc0000000: print('   %x: %d instructions, %d bytes, fnv %x' % (a, len(words(d)[0]), words(d)[1], fnv(d))); assert asm(text(d)) == d[:words(d)[1]]; '-v' in A and print('\n'.join(text(d)))
                else: print('   %x: %s' % (a, d.hex(' ', 4)))
        V = make([s]); o, y = blocks(V, 7744); print('set %s: %d variants, %d bytes to load' % (s, len(V), len(o)))
elif __name__ == '__main__' and A[0] == 'search': search(float(A[1]) if len(A) > 1 else 600, int(A[2]) if len(A) > 2 else 1)
elif __name__ == '__main__':
    proof = A[0] == 'proof'; A = A[1:] if proof else A; names = [] if A[0] == 'passes' else A[0].split(','); RN = int(A[1]) if len(A) > 1 else (8 if not names else 3); V = make(names); K = [n for n, _ in V]; B = Bench(); D = {k: [] for k in K}
    try:
        B.go(V)
        if proof:
            os.makedirs('@BO3@/logs/snap/post', exist_ok=True)
            for i, k in enumerate(K):
                if i and not any(a >= 0xc0000000 for a, _ in V[i][1]): continue
                print(B.send(B.f, '%s; wait 400; snap c0ca0000 2d0000 c09c0000 2d0000 c0f80000 2d0000 c1260000 384000 c0640000 40000 c2e50000 20000' % B.set(i), 60, 1.5, 2).strip()[-40:]); time.sleep(.5); d = B.get(B.f, B.T + 'tee_dump.bin'); n = re.sub(r'[^\w.+-]', '_', k)[:60]; open('@BO3@/logs/snap/post/%02d_%s.bin' % (i, n), 'wb').write(d); print(k, len(d))
        else:
            for r in range(RN):
                N = list(range(len(V))) if r % 2 == 0 else list(range(len(V)))[::-1]; N = [0] + N if r else N
                for i, x in zip(N, B.measure(N)): D[K[i]].append(x)
            res = {}
            for k in K:
                S = {q: [v for _, s in D[k] for v in s.get(q, [])] for q in (23, 45)}; row = rows(D[k]); res[k] = {'passes': row, 'steps': {q: med(v) for q, v in S.items()}, 'raw': [{i: r[i][1] - r[i][0] for i in r} for r, _ in D[k]], 'rawsteps': S}
                if not names: print('%-22s' % k + ' step 23 %.3f ms, step 45 %.3f ms, passes together %.3f, between them %.3f' % (res[k]['steps'][23], res[k]['steps'][45], sum(v[0] for v in row.values()), sum(v[1] for v in row.values()))); print('\n'.join('   %-22s %.4f ms   gap before it %.4f   (%d)' % (NAME[i], *v) for i, v in row.items()))
                else: print('%-60s step 23 %.3f  colour correction %.4f  edge smoothing %.4f  output %.4f  step 45 %.3f' % (k[:60], res[k]['steps'][23], row.get(12, (0,))[0], (row.get(14) or row.get(15) or (0,))[0], row.get(16, (0,))[0], res[k]['steps'][45]))
            os.makedirs(H + 'res', exist_ok=True); json.dump(res, open(H + 'res/%s.json' % ('_'.join(names) or 'passes'), 'w', newline='\n'))
    finally: B.close()
