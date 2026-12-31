"""t_d2.py: part D, own cases: (a) memory that differs behind a list (game against part), (b) lists changed by chance: what can be seen must stay the same; (c) deliberate mistakes in the part must be found"""
from t_d import *; import collections
random.seed(int(ARG[1]) if len(ARG) > 1 else 5); N = int(ARG[0]) if ARG else 60
NOCLR = {0x328, 0x330, 0x334, 0x338, 0x33c, 0x340, 0x344}            # test, function and operation of the stencil do not count for a clear (its mask 0x32c does)
def visible(R):
    """draws with everything that decides about the picture; the stencil memory is followed as a list of what was done to it since the last clear"""
    sten = []; o = []
    for d in R:
        if d[0] == 'CLEAR':
            if d[1] & 2: sten = []
            if d[1] & ~2: o.append(('CLEAR', d[1], tuple(sorted((k, v) for k, v in d[2].items() if k not in NOCLR and (k != 0x32c or d[1] & 2)))))
            continue
        if d[0] != 'DRAW': o.append(d); continue                      # 'END' = constants of the elements that stay behind the list
        _, prim, st, C, V, S, n, inl = d; t = st.get(0x328)
        if t and S.get(0x32c) and drawcmp.useless(d): sten = sten + [(S[0x330], S[0x334], S[0x338], tuple(S.get(q) for q in (0x33c, 0x340, 0x344)), tuple(V), tuple(sorted(C.items())), st.get(0x8c0), st.get(0x8c4))]; continue
        if drawcmp.useless(d) and not t: continue
        o.append((prim, tuple(sorted((k, v) for k, v in st.items())), tuple(sorted(C.items())), tuple(V), n, inl, (S[0x330], S[0x334], S[0x338], tuple(sten)) if t else None))
    return o
BL = {}
def flat(m, b):
    """the command list with the called blocks (programs of a material) written in place"""
    w = struct.unpack('>%dI' % (len(b) // 4), b); i = 0; o = []
    while i < len(w):
        h = w[i]
        if h & 0xe0000003 != 0x20000000 and h & 3 == 2:
            if h not in BL:
                a = 0x30000000 + (h & 0x1ffffffc); q = []; j = 0; x = struct.unpack('>256I', m.read(a, 1024))
                while x[j] != 0x20000: k = x[j] >> 18 & 2047; assert not x[j] & 3 and j < 250; q += x[j:j + 1 + k]; j += 1 + k
                BL[h] = q
            o += BL[h]; i += 1; continue
        if h & 3 or h & 0xe0000003 == 0x20000000: o.append(h); i += 1; continue
        k = h >> 18 & 2047; o += w[i:i + 1 + k]; i += 1 + k
    return struct.pack('>%dI' % len(o), *o)
def once(m, c, lst, vp, v, blob, sw=0):
    m.reset(); patch(m, v, sw); m.write(lst, blob); m.w32(CNT, 5); b, r, p0 = go(m, c, 0x3cfb80, vp); L = [x for x in parse(blob) if not x[2] & 0x80 and x[1] not in (1, 6, 7, 29)]; Q = m.r32(W, 5); end = m.read((406 << 16) - 18448 + 5152, 32) if L and L[-1][1] == 23 else b''; return b, drawcmp.draws(m, flat(m, b), G0)[0] + [('END', end.hex())], Q, m.r32(CNT)
def mutate(blob, rnd, kind):
    L = [(blob[p:p + sz], ty, fl) for p, ty, fl, sz in parse(blob)]; O = []
    pl = {'mask': .03, 'test': .06, 'none': 0}[kind]
    for b, ty, fl in L:
        b = bytearray(b)
        if ty == 23:
            if kind != 'mask' or not b[19] & 0x80: b[18] = 0; b[19] &= 0x7f
            x = rnd.random()
            if x < pl and kind == 'test': b[18] = rnd.randint(1, 3)
            elif x < pl + .05: b[18] = rnd.randint(1, 3); b[19] |= 0x80
        O.append((bytes(b), ty, fl))
    for _ in range(rnd.randint(0, 6)):                                # commands leave / change places / come twice
        i, j = rnd.randrange(len(O)), rnd.randrange(len(O)); x = rnd.random()
        if x < .4: O[i], O[j] = O[j], O[i]
        elif x < .7: O.insert(j, O[i])
        elif len(O) > 5: O.pop(i)
    if rnd.random() < .3: i = rnd.randrange(len(O)); b = bytearray(O[i][0]); b[5] = 0x80 | rnd.randint(0, 25); O[i] = (bytes(b), O[i][1], b[5])
    if rnd.random() < .3:
        q = [i for i, x in enumerate(O) if x[1] == 5]
        if q: i = rnd.choice(q); b = bytearray(O[i][0]); b[8] = rnd.choice((1, 2, 3, 0xf0, 0xf2, 0xf3)); O[i] = (bytes(b), 5, O[i][2])
    r = b''.join(x[0] for x in O); return r + bytes(16) if len(r) < 0x7000 else blob
if __name__ == '__main__':
    versions = ['post', 'mine'] if len(ARG) < 3 else ['mine']
    if len(ARG) > 2:                                                  # deliberate mistakes in the machine code
        src = open(SRC['mine']).read()
        MUT = {'m1 level not looked at': ('    bne 8f                      # asks the stencil: everything stays', '    nop'),
               'm2 clear with other bits left out': ('    cmpwi 0,2                   # stencil alone\n    bne 8f', '    andi. 0,0,2\n    beq 8f'),
               'm3 writing mark not looked at': ('2:  lbzx 0,3,0\n    andi. 0,0,0x80\n    beq 8f', '2:  lbzx 0,3,0\n    andi. 0,0,0x80\n    nop'),
               'm4 a mask as the last command': ('6:  cmpwi 12,0\n    bne 8f', '6:  cmpwi 12,0\n    nop'),
               'm5 other drawing commands behind a mask': ('    cmpwi 12,0                  # any other drawing command directly behind a mask: it could use constants of the mask\n    bne 8f', '    cmpwi 12,0\n    nop'),
               'm6 clear counter not set': ('    stw 0,30024(4)              # 1987548', '    nop'),
               'm7 commands for extra pictures count': ('    andi. 7,7,0x80              # for another picture, does not run here\n    bne 5f', '    andi. 7,7,0x80\n    nop'),
               'm8 clear of colours behind a mask': ('    andi. 0,0,0xfd\n    beq 5f', '    andi. 0,0,0xfd\n    b 5f')}
        for k, (x, y) in MUT.items():
            assert src.count(x) == 1, k; p = H + 'out/mut.S'; open(p, 'w', newline='\n').write(src.replace(x, y)); CODE[k] = ppcrun.ppc([p], AT, defs=('MASKW=%#x' % W,), out='attack_cond_mut'); versions.append(k)
    for sn in ('r20', 'fire'):
        m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888); base = m.read(lst, 0x4000)
        # (a)
        X = {}
        for v in ['game'] + versions:
            b, R, w, k = once(m, c, lst, vp, v, base); d = {}
            for a, old, new in m.changed():
                for i in range(0, len(new) - 3, 4): d[a + i] = new[i:i + 4]
            X[v] = d
        for v in versions:
            q = sorted(a for a in set(X['game']) | set(X[v]) if X['game'].get(a) != X[v].get(a)); r = []
            for a in q:
                if r and a - r[-1][1] <= 64: r[-1][1] = a
                else: r.append([a, a])
            print(sn, v, 'words that differ', len(q), ' '.join('%x..%x' % tuple(x) for x in r)[:700])
        # (b)
        T = collections.Counter(); bad = 0
        for n in range(N):
            rnd = random.Random(random.random()); kind = rnd.choice(('none', 'mask', 'test')); blob = mutate(base, rnd, kind)
            try: A = once(m, c, lst, vp, 'game', blob)
            except AssertionError as e: T['game itself stops'] += 1; continue
            vA = visible(A[1])
            for v in versions:
                B = once(m, c, lst, vp, v, blob); same = vA == visible(B[1]); T[v, kind, 'left out' if B[2][0] else 'as the game', 'same' if same else 'DIFFERENT', 'counter ok' if A[3] == B[3] else 'counter %d instead of %d' % (B[3], A[3])] += 1
                if not same and bad < 3: bad += 1; open(H + 'out/bad_%s_%d.bin' % (sn, n), 'wb').write(blob); print('  bad', v, n, kind, len(vA), len(visible(B[1])))
                if not B[2][0] and A[0] != B[0]: print('  not left out but another stream', v, n)
        for k, x in sorted(T.items(), key=str): print('  ', x, k)
        m.close()
