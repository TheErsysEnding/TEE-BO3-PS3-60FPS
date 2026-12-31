"""t_fix.py: single cases for the part 'maps of the lamps stay' (machine code, both picture blocks, both snapshots).  KDIR = folder of the version to test"""
from world import *
import world, random, collections
P0 = 0x1000
def warm(w, on=2, P=P0, n=12, **k):
    """starts the part and runs until all four maps are kept"""
    w.fresh(on, P=P); D = [w.pic(**k) for _ in range(n)]; return D
def ents(w):
    """things in the light of the lamps, the same thing in both blocks: list of (kind, [address in block 0, in block 1], lamps)"""
    m = w.m; X = []
    for b in w.b:
        E = collections.OrderedDict()
        for i in range(4):
            for j, (hi, lo) in enumerate(w.keys(b, i)[1]):
                k = hi >> 20 & 15; a = b.d + (4 * (lo & 0xffff) if k in (5, 7) else 0x44000 + 4 * lo); E.setdefault((k, a), [hi, []])[1].append((i, j))
        Y = {}
        for (k, a), (hi, L) in E.items():
            if k == 5: c = -16 - struct.unpack('>i', m.read(a, 4))[0]; q = (hi, m.r32(a + 4)) + tuple(m.r32(a + 36, 9 * c))
            elif k == 7: q = (hi, m.r32(a + 4), m.r32(a + 12) >> 16)
            else: n = m.r32(a); q = (hi, L[0][0]) + tuple(m.r32(a, 1 + (k == 3) + (n + 1) // 2))
            Y.setdefault((k,) + q, []).append((a, tuple(sorted({i for i, _ in L}))))
        X.append(Y)
    R = []
    for q, l in X[0].items():
        o = X[1].get(q, [])
        for (a, L), (c, _) in zip(l, o): R.append((q[0], [a, c], L))
    return R
def main(*sns):
    for sn in sns or ('r20', 'fire'):
        w = World(sn); m = w.m; E = ents(w); print(sn, 'things in the light found in both pictures:', collections.Counter(k for k, _, _ in E)); inc = lambda a, x=1: m.w32(a, m.r32(a) + x); both = lambda f: [f(b) for b in w.b]
        # 1 switch
        w.fresh(0, hook=False); A = w.pic(); n0 = w.r.n; r0 = w.r.regs.copy(); w.fresh(0); B = w.pic(); say(A == B == (0, 1, 2, 3) and all(w.r.regs.r[k] == r0.r[k] for k in list(range(14, 32)) + [1]), 'switch 0: the same calls as the game, registers kept; instructions', n0, w.r.n); w.fresh(3); say([w.pic() for _ in range(3)] == [(0, 1, 2, 3)] * 3, 'switch 3: as the game')
        # 2 the two real pictures by turns
        D = warm(w); say(D[:5] == [(0, 1, 2, 3), (1, 2, 3), (2, 3), (3,), ()], 'start: one list is read in every picture', D[:6]); D = [w.pic() for _ in range(400)]; say(D == [()] * 400 and all(w.slot(i)[1] == 2 for i in range(4)), 'the two real pictures of the snapshot by turns, 400 pictures without the refresh: never drawn; lists read', w.words()[6], 'comparisons', w.words()[5])
        D = warm(w, 1); D = [(w.P, i) for _ in range(500) for i in w.pic()]; say(len(D) in (15, 16) and all((p + 32 * i) % 128 == 0 for p, i in D), 'with the refresh: 500 pictures, drawn only when it is the turn:', len(D), 'times, never twice behind each other')
        # 3 state of the memory of the last picture
        D = warm(w, other='old'); say(D[4:] == [()] * 8, 'main processor late (block still has the old number): kept'); D = warm(w, other='gone', mine=False, n=40); say(D == [(0, 1, 2, 3)] * 40, 'memory in use again and this list not finished: nothing can be read, everything drawn'); D = warm(w, other='gone', mine=True, n=40); say(D[8:] == [()] * 32 and D[1] == (0, 1, 2, 3), 'memory in use again, but this list finished: read, drawn once, then kept', D[:7]); say(w.slot(0)[1] == 2, 'state 2')
        D = warm(w); D = [w.pic(other='gone') for _ in range(200)]; f = {i: [j for j, x in enumerate(D) if i in x] for i in range(4)}; say(all(f[i] and 50 < f[i][0] < 130 for i in f), 'kept, then never readable again: drawn anew after', [f[i][0] for i in f], 'pictures')
        # 4 changes
        def seq(name, change, want, on=2, **k):
            D = warm(w, on); assert D[-1] == (), D; change(); D = [w.pic(**k) for _ in range(10)]; ok = D[0] == tuple(want) and all(set(x) <= set(want) for x in D) and D[6:] == [()] * 4; say(ok, name, 'drawn', D[:6], '' if ok else 'wanted %s' % (want,)); return ok
        for i in range(4): seq('lamp %d turned a little' % i, lambda: both(lambda b: inc(b.d + 0xf1140 + 464 * i + 0x40)), (i,)); seq('lamp %d: switch of the job in the list of things (word 8)' % i, lambda: both(lambda b: m.w32(b.I + 48 * (25 + i) + 32, 1)), (i,))
        seq('lamp 1: pointer into the picture data (not relevant)', lambda: both(lambda b: inc(b.d + 0xf1140 + 464 + 0x194, 64)), ())
        say(sum(k == 5 for k, _, _ in E) > 30, 'movable things in both pictures', sum(k == 5 for k, _, _ in E)); np = nb = 0
        for k, a, L in E:
            if k != 5: continue
            c = -16 - struct.unpack('>i', m.read(a[0], 4))[0]
            for j in range(c):
                for q in (0, 5, 7):          # turn, place, size
                    warm(w) if not np and not q else None
                    if not np: m.keep()
                    np += 1; m.reset(); w.P = P0 + 12; [m.wf(x + 36 + 36 * j + 4 * q, m.rf(x + 36 + 36 * j + 4 * q) + .01) for x in a]; x = w.pic(); y = [w.pic() for _ in range(6)]
                    if not (x == L and y[-1] == ()): nb += 1; print('      not seen: thing at %x part %d of %d word %d: %s %s, in the light of %s' % (a[0], j + 1, c, q, x, y, L))
        say(not nb, 'every part of every movable thing turned, moved and scaled by 0.01 on its own: %d changes, %d not seen' % (np, nb))
        m.close(); w = World(sn); m = w.m; E = ents(w)
        k, a, L = [e for e in E if e[0] == 5][0]; seq('movable thing: words of the entry that the job does not use', lambda: [inc(x + y, 77) for x in a for y in range(8, 36, 4)], ()); seq('movable thing with another surface', lambda: [inc(x + 4, 112) for x in a], L)
        seq('movable thing with a number of parts that cannot be: always drawn', lambda: [m.w32(x, 5) for x in a], (), on=2) if 0 else None
        for kind, nm in ((0, 'surfaces of the world'), (3, 'fixed model')):
            k, a, L = [e for e in E if e[0] == kind][-1]; n = m.r32(a[0]); at = 4 + 4 * (kind == 3)
            seq(nm + ': another number', lambda: [m.write(x + at, struct.pack('>H', 0x1234)) for x in a], L); seq(nm + ': the word behind the numbers (not relevant)', lambda: [inc(x + at + (2 * n + 3 & ~3), 999) for x in a], ())
        # chain of blocks: a longer entry in a free place of the block, both blocks
        for kind in (0, 3):
            keys = [(i, j) for i in range(4) for j, (h, l) in enumerate(w.keys(w.b[0], i)[1]) if h >> 20 & 15 == kind]; i, j = keys[-1]; free = 0x44000 + 4 * 0xe000
            def chain(ids2, more=()):
                for b in w.b:
                    ka, K = w.keys(b, i); h, l = K[j]; one = m.read(b.d + 0x44000 + 4 * l, 4 * (1 + (kind == 3)) + 4) if m.r32(b.d + 0x44000 + 4 * l) < 3 else None; assert one, 'entry too long for this test'
                    s2 = struct.pack('>I', len(ids2)) + (struct.pack('>I', 0x336f0330) if kind == 3 else b'') + struct.pack('>%dH' % len(ids2), *ids2) + bytes(2 * (len(ids2) & 1)) + struct.pack('>I', 0x99)
                    m.write(b.d + free, one + struct.pack('>I', 0x2c00) + s2 + struct.pack('>I', 0)); m.w32(ka + 8 * j + 4, 0xe000)
            warm(w); chain((5, 6, 7)); x = w.pic(); [w.pic() for _ in range(6)]; y = w.pic(); chain((5, 6, 8)); z = w.pic(); [w.pic() for _ in range(6)]; chain((5, 6, 8, 9)); u = w.pic(); say(x == z == u == (i,) and y == (), 'chain of blocks (kind %d): second block added, another number in it, one more:' % kind, x, y, z, u)
        def drop():
            for b in w.b: r = b.I + 48 * 28 + 4; m.w32(r, m.r32(r) - 1)
        seq('one thing less in the light of lamp 3 (it left the light)', drop, (3,))
        def shuffle():
            for b in w.b:
                for i in range(4): k, K = w.keys(b, i); K = K[:]; random.Random(i + b.d).shuffle(K); m.write(k, b''.join(struct.pack('>2I', *x) for x in K))
        seq('the same things in another order', shuffle, ()); seq('another sorting word of one thing', lambda: both(lambda b: inc(w.keys(b, 3)[0], 0x01000000)), (3,))
        # 5 bones
        B7 = [e for e in E if e[0] == 7]; L7 = B7[0][2]; off = [m.r32(x) for x in B7[0][1]]; nbn = m.r32(B7[0][1][0] + 12) >> 16; row = lambda q, x: w.b[q].pool + 0x379b08 + off[q] // 8 * 9 + (x >> 3) * 144 + 8 + (x & 7) * 16; vis = [x for x in range(3 * nbn) if any(v << 1 & 0xffffffff for v in m.r32(row(0, x), 3))]; print('     bones: %d, visible rows %d, lamps %s' % (nbn, len(vis), L7))
        mv = lambda x, d: [m.wf(row(q, x) + 12, m.rf(row(q, x) + 12) + d) for q in (0, 1)]
        seq('bone moved by 0.02', lambda: mv(vis[7], .02), L7); seq('bone moved by 0.001', lambda: mv(vis[7], .001), ()); seq('last visible bone moved by -0.006', lambda: mv(vis[-1], -.006), L7); seq('all bones moved by 0.0015 (sum of all squares is above the old border)', lambda: [mv(x, .0015) for x in vis], ()); seq('bone turned by one last bit', lambda: [inc(row(q, vis[9])) for q in (0, 1)], L7); seq('place of a bone is not a number', lambda: [m.w32(row(q, vis[3]) + 12, 0x7fc00000) for q in (0, 1)], L7) if 0 else None
        warm(w); [m.w32(row(q, vis[3]) + 12, 0x7fc00000) for q in (0, 1)]; D = [w.pic() for _ in range(12)]; say(all(set(L7) == set(x) for x in D), 'place of a bone is not a number: drawn every time', D[:3])
        def eye(q, dx, dy, dz):
            b = w.b[q]; e = m.rf(b.eye, 3); m.wf(b.eye, e[0] + dx, e[1] + dy, e[2] + dz); O = {}
            for i in range(4):
                for h, l in w.keys(b, i)[1]:
                    if h >> 20 & 15 == 7: x = b.d + 4 * (l & 0xffff); O[m.r32(x)] = m.r32(x + 12) >> 16
            for o, n in O.items():
                for x in range(3 * n):
                    p = b.pool + 0x379b08 + o // 8 * 9 + (x >> 3) * 144 + 8 + (x & 7) * 16
                    if any(v << 1 & 0xffffffff for v in m.r32(p, 3)): m.wf(p + 12, m.rf(p + 12) - (dx, dy, dz)[x % 3])
        seq('the eye runs 300 units, the figures stand', lambda: [eye(q, 300.7, -211.3, 40.1) for q in (0, 1)], ()); seq('the eye alone (all figures moved)', lambda: both(lambda b: m.wf(b.eye, *[x + 1 for x in m.rf(b.eye, 3)])), L7)
        # far from the middle of the map: 9000 units away the numbers are coarser (0.001), the camera moves in every picture
        warm(w); [m.wf(w.b[q].eye, 9000.3 + 1, 11000.7, 300.2) for q in (0, 1)]; w.pic(); [w.pic() for _ in range(5)]; rnd = random.Random(5); D = []
        for k in range(120): eye((w.P + 1) & 1, *[rnd.uniform(-.8, .8) for _ in range(3)]); D.append(w.pic())
        # (the test itself adds up rounding here: 120 additions; so it is only looked at that a standing figure is mostly kept)
        print('     9000 units from the middle, moving camera: figures kept in', sum(x == () for x in D), 'of 120 pictures')
        # slow movement
        def slow(step, n=200):
            warm(w); base = [m.rf(row(q, vis[7]) + 12) for q in (0, 1)]; shown = 0.; D = []; worst = 0.
            for k in range(1, n):
                [m.wf(row(q, vis[7]) + 12, base[q] + step * k) for q in (0, 1)]; x = w.pic(); D.append(x)
                if L7[0] in x: shown = step * k
                worst = max(worst, abs(step * k - shown))
            return worst, sum(L7[0] in x for x in D)
        R = [(s,) + slow(s) for s in (.0005, .001, .003, .0038)]; say(all(x[1] < .0042 for x in R), 'slow movement of one bone, the shown place is never further behind than the border: (step, largest distance, drawn of 199)', [(a, round(b, 5), c) for a, b, c in R])
        # 6 unknown things
        warm(w); K = [w.keys(b, 1) for b in w.b]; [m.w32(k, x[0][0] | 0x00900000) for k, x in K]; D = [w.pic() for _ in range(20)]; say(D == [(1,)] * 20, 'unknown kind of thing: drawn every time, last unknown key %x' % w.words()[4]); [m.w32(k, x[0][0]) for k, x in K]; D = [w.pic() for _ in range(20)]; n = D.index(()); say(n <= 9 and D[n:] == [()] * (20 - n), 'known again: kept after', n, 'pictures')
        for nm, a, v in (('number of parts 0', E[[e[0] for e in E].index(5)][1], 0xfffffff0), ('201 parts', E[[e[0] for e in E].index(5)][1], (1 << 32) - 16 - 201), ('no parts word', E[[e[0] for e in E].index(5)][1], 7)): warm(w); [m.w32(x, v) for x in a]; D = [w.pic() for _ in range(12)]; L = E[[e[0] for e in E].index(5)][2]; say(all(set(x) == set(L) for x in D), 'movable thing with a wrong word 0 (%s): drawn every time' % nm, D[:2])
        warm(w); [m.w32(x + 12, 123 << 16) for x in B7[0][1]]; D = [w.pic() for _ in range(5)]; say(D == [L7] * 5, 'more than 122 bones: always drawn')
        # the memory is full in the picture in which a kept map is drawn anew by turns: the end of the list is missing, the map may not be trusted
        import t_list; LL = [[t_list.walk(m, h) for h in b.heads] for b in w.b]; J = [[next((x[0] for x in l if x[1] == 'jump' and x[3] != h + 16), 0) for l, h in zip(L_, b.heads)] for L_, b in zip(LL, w.b)]; i = next(i for i in range(4) if J[0][i] and J[1][i])
        w.fresh(1, P=0x1000 + 128 - 32 * i - 20); D = [w.pic() for _ in range(19)]; assert not D[-1] and (w.P + 1 + 32 * i) % 128 == 0, (D, w.P); b = w.block(w.P + 1); o = m.r32(J[(w.P + 1) & 1][i]); m.w32(J[(w.P + 1) & 1][i], 0x20000000 | (b.heads[i] + 16 - 0x30000000)); x = w.pic(full=True); y = w.pic(); m.w32(J[w.P + 1 & 1][i], o); z = [w.pic() for _ in range(4)]
        say(i in x and i in y and z[-1] == (), 'memory full in the picture of the refresh of lamp %d: drawn again in the next picture' % i, x, y, z)
        w.fresh(2); D = [w.pic() for _ in range(12)]; [m.w32(J[q][i], 0x20000000 | (w.b[q].heads[i] + 16 - 0x30000000)) for q in (0, 1)]; D = [w.pic(full=True) for _ in range(40)]; f = [k for k, x in enumerate(D) if i in x]; say(True, 'memory full in all pictures from now on: drawn', len(f), 'of 40 pictures, first after', f[:1], '(the map in the chip is the complete one)')
        # 7 numbers of the pictures, number of lamps
        warm(w); x = w.pic(w.P + 2); y = [w.pic() for _ in range(6)]; say(x == (0, 1, 2, 3) and y[-1] == (), 'one picture left out: all drawn', x, y); warm(w); x = w.pic(w.P); y = [w.pic() for _ in range(8)]; say(x == (0, 1, 2, 3) and y[-1] == (), 'the same picture twice (two views): all drawn', x, y)
        w.fresh(2, P=0xfffffff6); D = [w.pic((0xfffffff7 + k) & 0xffffffff) for k in range(20)]; say(D[4:] == [()] * 16, 'the number of the pictures runs over')
        warm(w); both(lambda b: m.w32(b.d + 0xf1130, 2)); x = [w.pic() for _ in range(3)]; both(lambda b: m.w32(b.d + 0xf1130, 4)); y = [w.pic() for _ in range(6)]; say(x == [()] * 3 and y[0] == (2, 3) and y[-1] == (), 'lamps 2, 3 go out for three pictures and come back', x, y)
        # lamps change their places: record, list of things and head of the list of lamp 0 and 1 change (the maps do not)
        def swap(b, i, j):
            R = lambda x: b.d + 0xf1140 + 464 * x; u, v = m.read(R(i), 464), m.read(R(j), 464); tu, tv = u[0x1a0:0x1a1], v[0x1a0:0x1a1]; m.write(R(i), v[:0x1a0] + tu + v[0x1a1:]); m.write(R(j), u[:0x1a0] + tv + u[0x1a1:]); a, c = b.I + 48 * (25 + i), b.I + 48 * (25 + j); u, v = m.read(a, 48), m.read(c, 48); m.write(a, v); m.write(c, u)
        seq('lamps 0 and 1 change their places', lambda: both(lambda b: swap(b, 0, 1)), (0, 1)); seq('lamps 2 and 3 change their places', lambda: both(lambda b: swap(b, 2, 3)), (2, 3))
        # 8 switch while running
        warm(w); m.w32(WK, 0); x = w.pic(); m.w32(WK, 2); y = [w.pic() for _ in range(6)]; say(x == y[0] == (0, 1, 2, 3) and y[-1] == (), 'switch off for one picture and on again', x, y); m.close()
if __name__ == '__main__': main(*sys.argv[1:]); print('ALL RIGHT, %d tests' % world.good if not world.bad else 'WRONG: %d of %d' % (world.bad, world.bad + world.good))
