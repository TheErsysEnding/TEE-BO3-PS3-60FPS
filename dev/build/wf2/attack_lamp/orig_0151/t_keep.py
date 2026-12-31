"""t_keep.py: the function of the game that puts the lamp maps into the command list (3dc0dc) with our hook in the interpreter, on the memory of both snapshots.
Which maps are drawn (call of 3e57f0) and which are kept, in many made-up sequences of pictures"""
import sys, struct, json, os, random; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.argv = sys.argv[:1]; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/shadow', '@BO3@/build/wf2/sim', '@BO3@/build/wf2/sim/lamp']; sys.dont_write_bytecode = True
import ppcrun, lists
P = '@BO3@/build/wf2/sim/lamp/part/'; BUILD = os.environ.get('BUILD', 'bo3zmt35s'); ELF = '@BO3@/build/%s.elf' % BUILD; J = json.load(open(P + os.environ.get('PART', 'part.json'))); AT, WK = int(J['at'], 16), int(J['work'], 16); ZERO = J['parts']['keep']['zero']; code = open(P + 'keep.bin', 'rb').read()
sym = {l.split()[2]: int(l.split()[0], 16) for l in ppcrun.wsl('cd @BO3_WSL@/build/wf2/sim/lamp/part && /usr/local/ps3dev/ppu/bin/ppu-nm keep.elf').splitlines() if len(l.split()) == 3}
bad = 0
def say(ok, *a):
    global bad
    bad += not ok; print('  ', 'ok   ' if ok else 'WRONG', *a)
class T:
    def __init__(s, sn):
        m = s.m = ppcrun.Machine(ELF, snap='@BO3@/logs/snap/' + sn); s.sn = sn; s.d, V = lists.views(m); s.v = [v for v in V if 0x1000000 < m.r32(v + 1904) < 0x2ca0000 and m.r32(v + 388) < 4][0]; s.I = m.r32(s.v + 1904); s.links = []; s.waits = 0; s.pool = m.r32(s.d + 0xca508); s.eye = s.d + 0x85100
        try: m.map(WK & ~0xfff, 0x2000)
        except Exception: pass
        m.write(AT, code); m.write(WK, bytes(ZERO)); s.old = m.r32(0x3dc198)
        def link(q): s.links.append((q.regs.r[3] & 0xffffffff, q.read(q.regs.r[4] & 0xffffffff, 48))); return 0
        def wait(q): s.waits += 1; s.wa = q.regs.r[3] & 0xffffffff; return 0
        m.hook(0x3e57f0, py=link); m.hook(0x421594, py=wait); s.pic = m.r32(s.d + 0xca60c); m.keep()
        m.write = m.poke; m.w32 = lambda a, *x: m.poke(a, struct.pack('>%dI' % len(x), *[y & 0xffffffff for y in x])); m.wf = lambda a, *x: m.poke(a, struct.pack('>%df' % len(x), *x))      # from now on every change is taken back by reset()
        s.starts = [struct.unpack('>12I', m.read(s.d + 0xda2d0 + 1872 * m.r32(s.v + 388) + 128 + 48 * (25 + i), 48))[5] for i in range(4)]
    def hooked(s, on): s.m.w32(0x3dc198, 0x48000000 | (sym['.lk_link'] - 0x3dc198) & 0x3fffffc | 1 if on else s.old)
    def go(s, pic=None):
        """one picture -> tuple of the maps that are drawn"""
        if pic is not None: s.m.w32(s.d + 0xca60c, pic & 0xffffffff)
        s.links.clear(); s.waits = 0; r = s.r = s.m.call(0x3dc0dc, s.d, s.v, check=False); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi, r)
        return tuple(s.starts.index(struct.unpack('>12I', x)[5]) for _, x in s.links)
    def keys(s, i): n, k = s.m.r32(s.I + 48 * (25 + i) + 4), s.m.r32(s.I + 48 * (25 + i)); return k, [s.m.r32(k + 8 * j, 2) for j in range(n)]
    def slot(s, i): return s.m.r32(WK + 32 + (ZERO - 32) // 4 * i, 4)
    def fresh(s, on=1): s.m.reset(); s.hooked(1); s.m.w32(WK, on)
if __name__ == '__main__':
    REF = {}
    for sn in ('r20', 'fire'):
        t = T(sn); m = t.m; print(sn, 'data %x view %x, picture %x, finished lists %s, place of the hook held %08x' % (t.d, t.v, t.pic, ' '.join('%x' % x for x in t.starts), t.old))
        A = t.go(); la = list(t.links); na = t.r.n; ra = t.r.regs.copy(); t.fresh(0); B = t.go(); say(A == B == (0, 1, 2, 3) and la == t.links and t.waits == 4, 'switch 0: the same four calls as the game', A, B, 'instructions %d, before %d' % (t.r.n, na)); say(all(t.r.regs.r[k] == ra.r[k] for k in list(range(14, 32)) + [1]), 'registers kept')
        p0 = 0x1000; t.fresh(); a = t.go(p0); n1 = t.r.n; b = t.go(p0 + 1); n2 = t.r.n; c = t.go(p0 + 2); n3 = t.r.n; say((a, b, c) == ((0, 1, 2, 3), (), ()) and t.waits == 4, 'first picture draws, the next ones keep all four:', a, b, c, 'instructions', n1, n2, n3, 'words', m.r32(WK, 8), 'states', [t.slot(i)[1] for i in range(4)])
        REF[sn] = m.read(WK, ZERO)
        n = 0; D = []
        for k in range(3, 300): x = t.go(p0 + k); D += [(k, i) for i in x]
        say(sorted((p0 + k + 32 * i) % 128 for k, i in D) == [0] * len(D) and len(D) in (9, 10), '297 pictures without a change: drawn anew', D)
        t.fresh(2); t.go(p0); D = [t.go(p0 + k) for k in range(1, 300)]; say(D == [()] * 299, 'switch 2 (test): 299 pictures without a change, never drawn anew'); t.fresh(3); D = [t.go(p0 + k) for k in range(4)]; say(D == [(0, 1, 2, 3)] * 4, 'switch 3: as the game')
        t.fresh(); [t.go(p0 + k) for k in range(300)]
        # the switch while running
        m.w32(WK, 0); x = t.go(p0 + 300); m.w32(WK, 1); y = t.go(p0 + 301); z = t.go(p0 + 302); say((x, y, z) == ((0, 1, 2, 3), (0, 1, 2, 3), ()), 'switch off, on again:', x, y, z)
        def seq(name, change, want, undo=None, base=True):
            """keep, then one change, then nothing more"""
            t.fresh(); t.go(p0 + 1); q = t.go(p0 + 2); change(); x = t.go(p0 + 3); w3 = m.r32(WK, 8); y = t.go(p0 + 4); z = t.go(p0 + 5)
            say(q == () and x == want and y == () == z, name, 'drawn', x, 'then', y, z, '' if x == want else 'wanted %s' % (want,), 'words', w3[:5])
        KEY = {i: t.keys(i) for i in range(4)}
        def rec(i, kind, nr=0): h, l = [k for k in KEY[i][1] if k[0] >> 20 & 15 == kind][nr]; return t.d + (0x44000 + 4 * l if kind in (0, 3) else 4 * (l & 0xffff)), l
        def users(a, kind): return tuple(i for i in range(4) if any(k[0] >> 20 & 15 == kind and t.d + (0x44000 + 4 * k[1] if kind in (0, 3) else 4 * (k[1] & 0xffff)) == a for k in KEY[i][1]))
        inc = lambda a, x=1: m.w32(a, m.r32(a) + x)
        for i in range(4): seq('lamp %d turned a little' % i, lambda: inc(t.d + 0xf1140 + 464 * i + 0x40), (i,))
        for i in range(4): seq('lamp %d: pointer into the picture data (not relevant)' % i, lambda: inc(t.d + 0xf1140 + 464 * i + 0x194, 64), ())
        a, l = rec(0, 5); seq('movable thing moved by one last bit', lambda: inc(a + 52), users(a, 5))
        a, l = rec(2, 5, -1); seq('movable thing of map 2 turned', lambda: inc(a + 44, 0x100), users(a, 5))
        a, l = rec(0, 5); seq('movable thing, free words of the entry (not relevant)', lambda: [inc(a + x, 77) for x in range(8, 36, 4)], ())
        a, l = rec(0, 5); seq('movable thing with another surface', lambda: inc(a + 4, 112), users(a, 5))
        a, l = rec(1, 0); seq('another surface of the world', lambda: m.write(a + 4, struct.pack('>H', 0x1234)), users(a, 0))
        a, l = rec(1, 0); n = m.r32(a); seq('number of the picture behind the entry (not relevant)', lambda: inc(a + 4 + (2 * n + 3 & ~3), 999), ())
        a, l = rec(0, 3); seq('another number of a fixed model', lambda: m.write(a + 8, struct.pack('>H', 0x1234)), users(a, 3))
        a, l = rec(3, 3); seq('one fixed model less', lambda: inc(a, 0xffffffff), users(a, 3))
        k, K = KEY[3]; seq('one thing less in map 3', lambda: m.w32(t.I + 48 * 28 + 4, len(K) - 1), (3,))
        seq('another sorting of one thing', lambda: inc(k, 0x01000000), (3,))
        def shuffle():
            for i in range(4):
                k, K = KEY[i]; L = K[:]; random.Random(i).shuffle(L); m.write(k, b''.join(struct.pack('>2I', *x) for x in L))
        seq('the same things in another order', shuffle, ())
        # bones: place of the first figure (relative to the eye)
        o = m.r32(rec(0, 7)[0]); z = t.pool + 0x379b08 + o // 8 * 9; nb = m.r32(rec(0, 7)[0] + 12) >> 16; print('     bones: offset %x at %x, %d bones' % (o, z, nb)); row = lambda x: z + (x >> 3) * 144 + 8 + (x & 7) * 16
        vis = [x for x in range(3 * nb) if any(w << 1 & 0xffffffff for w in m.r32(row(x), 3))]
        seq('bone moved by 0.02', lambda: m.wf(row(vis[7]) + 12, m.rf(row(vis[7]) + 12) + 0.02), (0,)); seq('bone moved by 0.001 (below the tolerance)', lambda: m.wf(row(vis[7]) + 12, m.rf(row(vis[7]) + 12) + 0.001), ())
        seq('bone turned by one last bit', lambda: inc(row(vis[9])), (0,)); seq('rows behind the last bone (not relevant)', lambda: inc(row(3 * nb), 55), () if 3 * nb % 8 else ())
        def eye(dx, dy, dz, back=False):
            e = m.rf(t.eye, 3); m.wf(t.eye, e[0] + dx, e[1] + dy, e[2] + dz); off = {m.r32(t.d + 4 * (l & 0xffff)): m.r32(t.d + 4 * (l & 0xffff) + 12) >> 16 for i in range(4) for h, l in KEY[i][1] if h >> 20 & 15 == 7}
            for o, nb in off.items():
                zz = t.pool + 0x379b08 + o // 8 * 9
                for x in range(3 * nb):
                    p = zz + (x >> 3) * 144 + 8 + (x & 7) * 16
                    if any(w << 1 & 0xffffffff for w in m.r32(p, 3)): m.wf(p + 12, m.rf(p + 12) - (dx, dy, dz)[x % 3])
        seq('the eye moves by 300 units, the figures stand', lambda: eye(300.7, -211.3, 40.1), ()); seq('the eye moves, the bones do not follow (all figures moved)', lambda: m.wf(t.eye, *[x + 1 for x in m.rf(t.eye, 3)]), (0,))
        # a slow movement adds up
        t.fresh(); t.go(p0 + 1); t.go(p0 + 2); D = []; b = m.rf(row(vis[7]) + 12)
        for k in range(3, 40): m.wf(row(vis[7]) + 12, b + 0.001 * (k - 2)); D += [(k, i) for i in t.go(p0 + k) if (p0 + k + 32 * i) % 128]
        say(6 <= len(D) <= 14 and all(i == 0 for _, i in D), 'slow movement of a bone by 0.001 a picture: map 0 drawn', [k for k, _ in D])
        # things that are not known
        k, K = KEY[1]; t.fresh(); t.go(p0 + 1); t.go(p0 + 2); m.w32(k, K[0][0] | 0x00900000); D = [t.go(p0 + x) for x in range(3, 8)]; say(D == [(1,)] * 5, 'unknown kind of thing: map 1 drawn every time', D, 'last unknown key %x' % m.r32(WK + 16)); m.w32(k, K[0][0]); D = [t.go(p0 + x) for x in range(8, 16)]; n = D.index(()); say(n <= 6 and D[n:] == [()] * (8 - n), 'after that known again: kept after', n, 'more pictures')
        # something moves all the time: it is compared in 2 of 9 pictures only, and kept again soon after it stops
        a, l = rec(2, 5, -1); t.fresh(); t.go(p0 + 1); t.go(p0 + 2); w0 = m.r32(WK, 8); D = []; I = []
        for x in range(3, 93): m.w32(a + 52, m.r32(a + 52) + 1); D.append(t.go(p0 + x)); I.append(t.r.n)
        w1 = m.r32(WK, 8); say(all(2 in x and not set(x) - {2} or (p0 + 3 + j + 32 * (set(x) - {2}).pop()) % 128 == 0 for j, x in enumerate(D)) and len(D) == 90, 'thing in the light of map 2 moves for 90 pictures: map 2 drawn in all of them, comparisons', w1[5] - w0[5] - 3 * 90, 'of 90, lists read', w1[6] - w0[6], 'instructions per picture', sum(I) // 90)
        D = [t.go(p0 + x) for x in range(93, 112)]; n = next(j for j, x in enumerate(D) if 2 not in x); say(n <= 9 and all(2 not in x for x in D[n:]), 'it stops: kept again after', n, 'pictures')
        a = rec(0, 7)[0]; t.fresh(); t.go(p0 + 1); t.go(p0 + 2); m.w32(a + 12, 123 << 16); D = [t.go(p0 + x) for x in range(3, 6)]; say(D == [(0,)] * 3, 'more than 122 bones: always drawn', D)
        # jumps of the picture counter, maps that were not asked for
        t.fresh(); t.go(p0 + 1); t.go(p0 + 2); x = t.go(p0 + 4); y = t.go(p0 + 5); z1 = t.go(p0 + 5); z2 = t.go(p0 + 6); say((x, y, z1, z2) == ((0, 1, 2, 3), (), (0, 1, 2, 3), ()), 'one picture left out: all drawn; the same picture twice: all drawn', x, y, z1, z2)
        t.fresh(); t.go(p0 + 1); t.go(p0 + 2); m.w32(t.d + 0xf1130, 2); x = t.go(p0 + 3); m.w32(t.d + 0xf1130, 4); y = t.go(p0 + 4); z1 = t.go(p0 + 5); say((x, y, z1) == ((), (2, 3), ()), 'two lamps go out for one picture and come back', x, y, z1)
        t.fresh(); a = [t.go(p) for p in (0xfffffffe, 0xffffffff, 0, 1)]; say(a[0] == (0, 1, 2, 3) and a[1] == () and set(a[2]) <= {0} and a[3] == (), 'picture counter runs over', a)
        # the finished list
        s0 = t.starts
        def lst(name, change, want, more=()):
            t.fresh(); t.go(p0 + 1); change(); D = [t.go(p0 + x) for x in range(2, 5)]; say(D == want, name, D, 'states', [t.slot(i)[1] for i in range(4)], 'words', m.r32(WK, 4))
        lst('list of map 1 not finished', lambda: m.w32(s0[1], 0x20000000 | s0[1] - 0x30000000), [(1,)] * 3)
        w = [(a, m.r32(a)) for a in range(s0[1] + 128, s0[1] + 6000, 4)]; up = next(a for a, x in w if x == 0x441efc and m.r32(a + 4) == 376)
        lst('report command in the list of map 1', lambda: m.w32(up, 0x441800), [(1,)] * 3); lst('program in the list itself', lambda: m.w32(up, 0x440b80), [(1,)] * 3); lst('return in the list', lambda: m.w32(up, 0x20000), [(1,)] * 3)
        # short index lists of the shadows: index address inside the command memory, allowed only in the marked area at its start
        ix = next(a for a, x in w if x == 0x8181c and m.r32(a + 8) & 15); q0 = t.pool - 0x30000000; print('     index address at %x: %08x %08x' % (ix, *m.r32(ix + 4, 2)), 'command memory %x begins with' % t.pool, ' '.join('%08x' % x for x in m.r32(t.pool, 4)))
        mark = lambda: m.w32(t.pool, 0x53434c31, 0x5a7e11b0, 0, 0x80000); lst('index list in the command memory without the mark', lambda: [m.w32(t.pool, 0, 0, 0, 0), m.w32(ix + 4, q0 + 0x1000)], [(1,)] * 3); lst('index list in the marked area (short list)', lambda: [mark(), m.w32(ix + 4, q0 + 0x7fff0)], [()] * 3)
        lst('index list behind the marked area', lambda: [mark(), m.w32(ix + 4, q0 + 0x80000)], [(1,)] * 3); lst('mark only half there', lambda: [mark(), m.w32(t.pool + 4, 0), m.w32(ix + 4, q0 + 0x1000)], [(1,)] * 3)
        ca = [(a, 0x30000000 + (x & 0x1ffffffc)) for a, x in w if x & 0xe0000003 == 2 and 0x304e0000 <= 0x30000000 + (x & 0x1ffffffc) < 0x304f0000]; say(len(ca) >= 2, 'calls of vertex programs in the list of map 1', ['%x' % c for _, c in ca])
        pr = ca[0][1]; ins = next(a for a in range(pr, pr + 700, 4) if m.r32(a) == 0x800b80) + 4
        for q in range(8):
            i4 = m.r32(ins + 16 * q, 4)
            if (i4[2] >> 6 & 3) == 3 or (i4[1] << 9 | i4[2] >> 23) & 3 == 3: break
        u = tuple(i for i in range(4) if any(0x30000000 + (m.r32(a) & 0x1ffffffc) == pr for a in range(s0[i] + 128, s0[i] + 6000, 4) if m.r32(a) & 0xe0000003 == 2) or i == 0 and pr == 0x304e7950); lst('vertex program that reads constant 411 too (map(s) %s)' % (u,), lambda: m.w32(ins + 16 * q + 4, i4[1] & ~0x1ff000 | 411 << 12), [u] * 3)
        w0 = m.r32(WK, 8); D = [t.go(p0 + x) for x in range(5, 120)]; w1 = m.r32(WK, 8); say(all(set(u) <= set(x) for x in D), 'the same for 115 more pictures: always drawn, lists read', w1[6] - w0[6], 'comparisons', w1[5] - w0[5], 'of', 115 * 4)
        t.fresh(0); t.go(p0); m.w32(WK, 1); a = t.go(p0 + 1); b = t.go(p0 + 2); say((a, b) == ((0, 1, 2, 3), ()), 'switched on in the middle', a, b)
        # the list is read again only when other things are in it
        a, l = rec(2, 5, -1); t.fresh(); t.go(p0 + 1); t.go(p0 + 2); n0 = t.r.n; m.w32(a + 52, m.r32(a + 52) + 0x100); x = t.go(p0 + 3); y = t.go(p0 + 4); n1 = t.r.n; m.w32(a + 4, m.r32(a + 4) + 112); x2 = t.go(p0 + 5); y2 = t.go(p0 + 6); n2 = t.r.n; say(n1 < 30000 < n2 < n0 and x == x2 == (2,) and y == y2 == (), 'finished list read again only for other things: instructions', n0, n1, n2, x, y, x2, y2)
        # more things than there is room for
        a, l = rec(0, 7); h = [k for k in KEY[0][1] if k[0] >> 20 & 15 == 7]; print('     things with bones in map 0:', len(h))
        t.r = None; m.close()
    # the look of one moment against the other one: camera 100 units away, minutes later
    for A, B in (('r20', 'fire'), ('fire', 'r20')):
        t = T(B); m = t.m; t.fresh(); w = bytearray(REF[A]); n = (ZERO - 32) // 4
        for i in range(4): struct.pack_into('>I', w, 32 + n * i, 0x1000 - 1)
        m.write(WK, bytes(w)); x = t.go(0x1000 + 1 - 1); say(x == (0,) or x == (), 'what %s drew against what %s shows: drawn' % (A, B), x, '(0 is the turn of the refresh at this number)'); m.write(WK, bytes(w)); [m.w32(WK + 32 + n * i, 0x1004) for i in range(4)]; x = t.go(0x1005); say(x == (), 'another number:', x, m.r32(WK, 5)); m.close()
    print('ALL RIGHT' if not bad else 'WRONG: %d' % bad)
