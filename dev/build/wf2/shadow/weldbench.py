"""weldbench.py: what do the steps 8 (sun), 9 (lamps), 12 (depth) cost per TRANSFORMED corner and what per INDEX?   (test tool, wrong pictures meanwhile)
These steps read only the position. Many corners lie at the same position but have other normals or texture coordinates, so the chip transforms them twice. The tool rewrites the index lists of these
steps in the running game IN PLACE (same address, same number of indices):   weld = every index names the first corner with the same position, same triangles in the same order
best = weld + best order of the triangles (queue of 24)     null = all three corners equal (no triangle is left: price of the draws and of reading the indices)
The steps 15 to 19 use the same lists: their texture coordinates are wrong meanwhile, their times show how much THEY depend on the number of transformed corners.
  weldbench.py make [recording]   PC: makes the lists out of a recording of this session -> weld_<rec>.pkl
  weldbench.py run [recording] [rounds] [scene]    console: compares the lists with the recording, measures, writes the old lists back and checks them"""
import sys, os, struct, pickle, re, time, collections; sys.path[:0] = ['@BO3@/build/wf2/mem', '@BO3@/src', '@BO3@/build/wf2/shadow']; A = sys.argv[1:]; sys.argv = ['x']
H = '@BO3@/build/wf2/shadow/'
def make(rec):
    from sm import M, draws, indices, ea, np; from vcache import fifo, tipsify, greedy
    m = M(rec); U = {}                                        # (address, count) -> set of position sources
    def src(d):
        o = []
        for k in range(16):
            f = d.G.get(0x1740 + 4 * k, 2)
            if f >> 4 & 15: o.append((d.G.get(0x1680 + 4 * k, 0), f >> 8 & 255, {(5, 4): 6, (2, 4): 12, (4, 4): 4, (7, 4): 4, (3, 2): 4}.get((f & 15, f >> 4 & 15), 4 * (f >> 4 & 15))))
        return tuple(o)
    for d in draws(m, (8, 9, 12)):
        if isinstance(d, tuple) or d.prim != 5 or not d.idx or not d.G.get(0x1820, 0) & 0x10: continue
        a = ea(m, d.G[0x181c] & 0x7fffffff, d.G[0x1820] & 1)
        if a >= 0xc0000000: continue
        r = []
        for f, n in d.R:                                       # pieces of 256 that follow each other
            if r and r[-1][0] + r[-1][1] == f: r[-1][1] += n
            else: r.append([f, n])
        for f, n in r: assert n % 3 == 0; U.setdefault((a + 2 * f, n), set()).update(src(d))
    print('%d index lists' % len(U)); cut = sorted({x for a, n in U for x in (a, a + 2 * n)}); L = sorted(U); P = []
    for a, b in zip(cut, cut[1:]):                             # pieces between all starts and ends; a piece used by several lists has to fit all of them
        S = [U[k] for k in L if k[0] <= a and b <= k[0] + 2 * k[1]]
        if not S: continue
        if any((a - k[0]) % 6 for k in L if k[0] <= a and b <= k[0] + 2 * k[1]) or (b - a) % 6: print('piece cut inside a triangle %x %x' % (a, b)); continue
        P.append((a, (b - a) // 2, set().union(*S)))
    T = collections.Counter(); V = {'weld': [], 'best': [], 'null': []}; old = []
    for a, n, S in P:
        I = m.arr(a, n, '>u2').astype(np.int64); u, J = np.unique(I, return_inverse=True); J = J.reshape(-1).astype(np.int64); R = []
        for o, s, z in sorted(S):
            b = ea(m, o & 0x7fffffff, o >> 31); lo, hi = int(u[0]), int(u[-1]); q = m.arr(b + lo * s, (hi - lo) * s + z, 'u1'); R.append(q[((u - lo) * s)[:, None] + np.arange(z)[None]])
        v = np.ascontiguousarray(np.concatenate(R, 1)); q = v.view(np.dtype((np.void, v.shape[1]))).reshape(-1); _, first, inv = np.unique(q, return_index=True, return_inverse=True); p = first[inv.reshape(-1)]
        W = p[J]; K = np.unique(W, return_inverse=True)[1].reshape(-1).astype(np.int64); bt, bo = fifo(W, 24), W
        for fn in (tipsify, greedy):
            c = W.reshape(-1, 3)[fn(K, int(K.max()) + 1, 24)].reshape(-1); t = fifo(c, 24)
            if t < bt: bt, bo = t, c
        T['idx'] += n; T['now'] += fifo(J, 24); T['weld'] += fifo(W, 24); T['best'] += bt; old.append((a, I.astype('>u2').tobytes())); V['weld'].append((a, u[W].astype('>u2').tobytes())); V['best'].append((a, u[bo].astype('>u2').tobytes())); V['null'].append((a, np.full(n, I[0]).astype('>u2').tobytes()))
        assert sorted(map(tuple, np.sort(p[J].reshape(-1, 3), 1).tolist())) == sorted(map(tuple, np.sort(bo.reshape(-1, 3), 1).tolist()))
    pickle.dump(dict(old=old, V=V), open(H + 'weld_%s.pkl' % rec, 'wb')); print('%d pieces, %d KB; transforms with a queue of 24: %s' % (len(P), T['idx'] / 512, dict(T)))
def blocks(live, new):
    """live = {start of an area: bytearray}: writes the pieces into a copy; answer: blocks of whole words that differ (short gaps are written too)"""
    O = []
    for s, b in live.items():
        import numpy as np; c = bytearray(b)
        for a, x in new:
            if s <= a < s + len(b): c[a - s:a - s + len(x)] = x
        d = np.flatnonzero(np.frombuffer(bytes(b), '>u4') != np.frombuffer(bytes(c), '>u4'))
        if not len(d): continue
        g = np.flatnonzero(np.diff(d) > 16); st = [int(d[0])] + [int(d[i + 1]) for i in g]; en = [int(d[i]) + 1 for i in g] + [int(d[-1]) + 1]; O += [(s + 4 * i, bytes(c[4 * i:4 * j])) for i, j in zip(st, en)]
    return O
def areas(old):
    O = []
    for a, x in old:
        i, j = a & ~4095, a + len(x) + 4095 & ~4095
        if O and i <= O[-1][1] + 0x8000: O[-1][1] = max(O[-1][1], j)
        else: O.append([i, j])
    return O
if __name__ == '__main__' and A[0] == 'make': make(A[1] if len(A) > 1 else 'frame2')
elif __name__ == '__main__' and A[0] == 'check':            # offline: the same steps on the recording instead of the console
    from sm import M; rec = A[1] if len(A) > 1 else 'frame2'; m = M(rec); D = pickle.load(open(H + 'weld_%s.pkl' % rec, 'rb')); AR = areas(D['old']); live = {a: bytes(m.arr(a, e - a, 'u1')) for a, e in AR}
    print(len(AR), 'areas', sum(e - a for a, e in AR) // 1024, 'KB'); ok = [all(live[s][a - s:a - s + len(x)] == x for s in live if s <= a < s + len(live[s])) for a, x in D['old']]; print('same as recorded', sum(ok), 'of', len(ok))
    for n, v in D['V'].items():
        B = blocks(live, v); c = {s: bytearray(b) for s, b in live.items()}; [c[s].__setitem__(slice(a - s, a - s + len(x)), x) for a, x in B for s in c if s <= a < s + len(c[s])]; print(n, len(B), 'blocks', sum(len(x) for a, x in B), 'bytes', all(c[s][a - s:a - s + len(x)] == x for a, x in v for s in c if s <= a < s + len(c[s])))
        back = [(a, live[s][a - s:a - s + len(x)]) for a, x in B for s in live if s <= a < s + len(live[s])]; [c[s].__setitem__(slice(a - s, a - s + len(x)), x) for a, x in back for s in c if s <= a < s + len(c[s])]; print('   back again', all(bytes(c[s]) == live[s] for s in c))
elif __name__ == '__main__' and A[0] == 'run':
    from remote import send; from ps3 import *; import ldfile, stepts, crowd
    rec = A[1] if len(A) > 1 else 'frame2'; RN = int(A[2]) if len(A) > 2 else 4; sc = int(A[3]) if len(A) > 3 else 0; D = pickle.load(open(H + 'weld_%s.pkl' % rec, 'rb')); AR = areas(D['old']); f = ftp(); x, y, yaw = stepts.SC[sc]
    send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500' % (crowd.total(), x, y, yaw, x, y, yaw), 20, 1.5, 6); live = {}; TAB = {}; NA = []; cur = []
    def snap():
        a = send(f, 'snap ' + ' '.join('%x %x' % (a, e - a) for a, e in AR), 60, 1.5, 2); assert 'snap ok' in a, a; time.sleep(1); d = get(f, T + 'tee_dump.bin'); o = 64; R = {}
        for a, e in AR: q = struct.unpack_from('>2I', d, o); assert q == (a, e - a), (q, hex(a)); R[a] = d[o + 8:o + 8 + e - a]; o += 8 + e - a
        return R
    def out(t):
        m = re.match(r'  (\S.{17}) +([0-9.]+)\s*$', t)
        if m: TAB.setdefault(m[1].strip(), {}).setdefault(NA[-1], []).append(float(m[2]))
        elif 'Bild (Abstand)' in t: TAB.setdefault('Bild (Abstand)', {}).setdefault(NA[-1], []).append(float(t.split()[-1]))
    back = []
    try:
        live = snap(); ok = [any(s <= a < s + len(b) and b[a - s:a - s + len(z)] == z for s, b in live.items()) for a, z in D['old']]; print('index lists as recorded: %d of %d' % (sum(ok), len(ok)), flush=True); assert sum(ok) > .8 * len(ok), 'other session: make a new recording and weldbench.py make <name> first'
        for r in range(2):
            for n in ('alt', 'weld', 'best', 'null'):
                if back: ldfile.load(f, back); back = []
                if n != 'alt': B = blocks(live, [v for v, k in zip(D['V'][n], ok) if k]); back = [(a, live[s][a - s:a - s + len(z)]) for a, z in B for s in live if s <= a < s + len(live[s])]; ldfile.load(f, B)
                NA.append(n); stepts.run(send, f, sc, RN, [(n, 'wait 300')], True, True, out)
        NM = ['alt', 'weld', 'best', 'null']; print('Szene %d, %d x 2 Durchgaenge, ms je Schritt; in Klammern Unterschied zu alt; Streuung zwischen den zwei Runden dahinter' % (sc, RN)); av = lambda v: sum(v) / len(v)
        for k, q in TAB.items():
            if 'alt' in q: print('  %-18s %8.3f ' % (k, av(q['alt'])) + ' '.join('%s %8.3f (%+.3f +-%.3f)' % (n, av(q[n]), av(q[n]) - av(q['alt']), max(max(q[n]) - min(q[n]), max(q['alt']) - min(q['alt'])) / 2) for n in NM[1:] if n in q), flush=True)
    finally:
        if back: ldfile.load(f, back)
        if live: z = snap(); print('old lists back:', all(bytes(z[a]) == bytes(live[a]) for a in live))
        print(send(f, 'gpu 0; pad 150 0008; wait 900; where', 12, 1.5).strip()[-110:]); f.quit()
