"""keytest.py file.S [seed] [n] [snap]: every part of the key on its own. The table is filled with the answers of object X, then an object Y with the SAME hash value (or in the same place) is asked that differs in one thing only and
has other answers in the original. Only such pairs count. Classes: hide ij (hidden bones moved from word i to word j), off (model switched off), attach (other attach bone, same dup handle), models (two models exchanged, same hash),
contents (other model at the same address), replaced (Y takes the place of X: nothing of X may be left), full (sets whose parents are not complete), count (word behind the last bone)"""
import sys, os, struct, random, time, collections; D = '@BO3@/build/wf1/attack_r2_server/'; sys.path[:0] = [D]; import seq, races; from seq import ppcrun, AT, WK, M, WSZ
def hv(q, L):
    n = q[154]; h = struct.unpack_from('>4I', q, 12); nb, = struct.unpack_from('>H', q, 152); s = sum(h[:3]) + (h[3] if nb > 96 else 0) & M
    for x in L: s = ((s << 3 | s >> 29) & M) + x & M
    return s * 0x85ebca6b & M | 1
def run(src, seed=1, N=60, snap='fire', say=True, stop=0):
    R = random.Random(seed); m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.option('strict', 1); m.thread('server'); m.map(0xd30000, 0x20000); b, sym = seq.build(src, {'WORK': WK}, AT, 'kt'); m.write(AT, b)
    m.w32(0x68c7cc, 0x38600000, 0x4e800020); m.map(0x40000000, 0x40000); m.write(WK, bytes(WSZ)); T = m.r32(0x10e17a4); own = 0x40100000; m.map(own, 65536 * 20 + 4096); m.w32(0x10e17a4, own); P = 0x12c71f0; mdl = []; by = collections.defaultdict(list)
    for i in range(1884):
        a = P + 196 * i; q = m.read(a, 196); nb = q[188]
        if nb and struct.unpack_from('>I', q, 0)[0]: mdl.append(a); by[nb].append(a)
    bones = {a: n for n, L in by.items() for a in L}; X, Y, LX, LY, OUT = 0x40001000, 0x40001200, 0x40002000, 0x40002100, 0x40003000; big = [a for a in mdl if bones[a] >= 40 and m.r32(a + 120)]; hit_ = [a for a in mdl if bones[a] >= 4]; dn = [0x9000]
    def dup(ms, wild=False):
        first = bones[ms[0]]; tot = sum(bones[x] for x in ms); prs = {}
        if tot > first:
            for _ in range(R.choice((0, 1, 3, 8))): x = R.randrange(first, tot); prs[x] = R.randrange(x)
        if wild:
            for _ in range(R.choice((1, 2, 4, 12))): x = R.randrange(1, tot); prs[x] = R.choice([y for y in range(tot) if y != x])
        bits = [0] * 6
        for x in prs: bits[x >> 5] |= 0x80000000 >> (x & 31)
        h = dn[0]; dn[0] = h + 40 if h < 0xff00 else 0x9000; m.write(own + h * 20 + 4, struct.pack('>6I', *bits) + b''.join(struct.pack('>HH', x, y) for x, y in sorted(prs.items())) + struct.pack('>HH', 0xffff, 0)); return h
    def models(lo=60, hi=128):
        while 1:
            ms = [R.choice(big)]; t = bones[ms[0]]
            for _ in range(R.randrange(6)):
                a = R.choice(hit_)
                if t + bones[a] <= hi: ms.append(a); t += bones[a]
            if lo <= t <= hi: return ms, t
    def attach(ms): return [0xffff] + [R.randrange(bones[ms[0]]) for _ in ms[1:]]
    def obj(a, l, ms, at, hide=(0,) * 6, off=0, h=0, flags=1): m.write(l, struct.pack('>%dI%dH' % (len(ms), len(at)), *ms, *at)); q = bytearray(160); struct.pack_into('>I6I', q, 8, l, *hide); struct.pack_into('>H', q, 128, h); struct.pack_into('>I', q, 132, off); struct.pack_into('>HBBH', q, 152, sum(bones[x] for x in ms), len(ms), 0, flags); m.write(a, bytes(q)); return hv(q, ms)
    def ref(a, k, mk=0, bits=None): m.write(OUT, bits + bytes(8) if bits else bytes(32)); r = m.call(sym['.o_hit'] if k == 'hit' else sym['.o_geo'] if k == 'geo' else 0x633204, a, *((mk, OUT) if k == 'geo' else (OUT,)), check=False); return m.read(OUT, 24) if r.ok else None
    def ask(a, k, mk=0, bits=None): m.write(OUT, (bits or bytes([0xcd] * 24)) + bytes(8)); m.call(sym[{'hit': '.pb_hit', 'geo': '.pb_geo', 'par': '.pb_par'}[k]], a, *((mk, OUT) if k == 'geo' else (OUT,))); return m.read(OUT, 24)
    MK = (0x2806831, 1, 0x10, 0x281, 0x800, 0x2000); cnt = collections.Counter(); bad = collections.Counter(); shown = 0
    def clear(): m.write(WK, bytes(WSZ))
    def wrong(c, *t):
        nonlocal shown; bad[c] += 1
        if say and shown < 8: shown += 1; print('WRONG', c, *t)
    m.map(WK + WSZ & ~4095, 8192); G = m.read(WK + WSZ, 1024); G0 = m.read(WK - 256, 256)
    def intact(c):
        """nothing behind or in front of the table was written, all versions are even and small, the lock is free"""
        v = m.r32(WK + 384, 64 * 32)[::32]
        if m.read(WK + WSZ, 1024) != G or m.read(WK - 256, 256) != G0 or any(x & 1 or x > 1 << 20 for x in v) or m.r32(WK + 4): wrong('table damaged', c, [hex(x) for x in v if x & 1 or x > 1 << 20][:4])
    def pair(c, mk):
        """X fills the table, Y is asked"""
        for k, x in (('hit', 0), ('geo', mk), ('geo', MK[1])):
            rx, ry = ref(X, k, x), ref(Y, k, x)
            if rx is None or ry is None or rx == ry: continue
            clear(); a = ask(X, k, x); a2 = ask(X, k, x); y = ask(Y, k, x); y2 = ask(Y, k, x); xx = ask(X, k, x); cnt[c] += 1
            if a != rx or a2 != rx or xx != rx: wrong(c + ' X', k, hex(x), a.hex(), rx.hex())
            if y != ry or y2 != ry: wrong(c, k, hex(x), 'table', y.hex(' ', 4), 'original', ry.hex(' ', 4))
    for r in range(N):
        mk = R.choice(MK); ms, t = models(97 if r & 1 else 60, 128 if r & 1 else 96); at = attach(ms); h = dup(ms); w = 4 if t > 96 else 3
        base = ref(X, 'hit') if obj(X, LX, ms, at, h=h) and 0 else None; hx = obj(X, LX, ms, at, h=h); used = int.from_bytes(ref(X, 'hit') or bytes(24), 'big'); ub = [i for i in range(t) if used >> 191 - i & 1]
        for i in range(w):                                              # hidden bones: a bit that hides a used bone moves from word i to word j: the sum stays the same
            for j in range(w):
                c = [x for x in ub if x >> 5 == i]
                if i == j or not c: continue
                x = R.choice(c); o1 = [0] * 6; o2 = [0] * 6; o1[i] = 0x80000000 >> (x & 31); o2[j] = o1[i]; a = obj(X, LX, ms, at, o2, h=h); b_ = obj(Y, LY, ms, at, o1, h=h); assert a == b_; pair('hide %d%d' % (i, j), mk)
        for x in range(192 - 32 * w):                                    # words 4 to 6 of a small object do not matter: same answers, nothing wrong
            if x % 37: continue
            o1 = [0] * 6; o1[w + (x >> 5)] = 0x80000000 >> (x & 31); obj(X, LX, ms, at, h=h); obj(Y, LY, ms, at, o1, h=h); clear(); ask(X, 'hit'); y = ask(Y, 'hit'); ry = ref(Y, 'hit'); cnt['words behind the last bone'] += 1
            if y != ry: wrong('words behind the last bone', y.hex(), ry.hex())
        obj(X, LX, ms, at, h=h); obj(Y, LY, ms, at, off=1 << R.randrange(len(ms)), h=h); pair('off', mk)
        if len(ms) > 1:
            a2 = list(at); j = R.randrange(1, len(ms)); a2[j] = R.randrange(bones[ms[0]]); obj(X, LX, ms, at, h=h); obj(Y, LY, ms, a2, h=h); pair('attach', mk)
            for _ in range(200):                                          # two other models with the same hash value: 8 * m1 + m2 stays the same
                k = R.randrange(1, 60) * R.choice((-1, 1)); j = R.randrange(len(ms) - 1); q = list(ms); q[j] += 196 * k; q[j + 1] -= 8 * 196 * k
                if q[j] in bones and q[j + 1] in bones and sum(bones[x] for x in q) <= 128 and (sum(bones[x] for x in q) > 96) == (t > 96):
                    if obj(X, LX, ms, at, h=h) == obj(Y, LY, q, at, h=h): pair('models', mk); break
        j = R.randrange(len(ms)); c = [x for x in by[bones[ms[j]]] if x != ms[j]]                                        # another model with the same number of bones at the same address
        if c:
            y = R.choice(c); obj(X, LX, ms, at, h=h); p, q = m.read(ms[j], 196), m.read(y, 196); r1 = {k: ref(X, *k) for k in (('hit', 0), ('geo', mk))}; clear(); [ask(X, *k) for k in r1]; m.write(ms[j], q)
            for k in r1:
                r2 = ref(X, *k)
                if r2 is None or r2 == r1[k]: continue
                cnt['contents'] += 1; g = ask(X, *k)
                if g != r2: wrong('contents', k, g.hex(), r2.hex())
            m.write(ms[j], p)
        # Y takes the place of X: all four places of the set are used, it is the turn of X
        ms2, t2 = models(97 if r & 2 else 60, 128 if r & 2 else 96); at2 = attach(ms2); hd = dup(ms2, True); hx = obj(X, LX, ms, at, h=h)
        for _ in range(3000):
            hi = [R.getrandbits(32) & R.getrandbits(32) & R.getrandbits(32) for _ in range(3)] + [0] * 3; hy = obj(Y, LY, ms2, at2, hi, h=hd)
            if hy >> 16 & 15 == hx >> 16 & 15: break
        mm = R.sample(MK, 3); K = [('hit', 0)] + [('geo', x) for x in mm]; xr = {k: ref(X, *k) for k in K}; clear(); [ask(X, *k) for k in K]; s = hx >> 16 & 15; tg = list(m.r32(WK + 128 + 16 * s, 4))
        if hx in tg:
            w0 = tg.index(hx); m.w32(WK + 128 + 16 * s, *[x or 0x11111111 * (i + 1) for i, x in enumerate(tg)]); m.w32(WK + 28, w0); o = R.sample(K, 4)
            for k in o:
                for z in range(2):
                    g = ask(Y, *k); ry = ref(Y, *k); cnt['replaced'] += 1
                    if ry is not None and g != ry: wrong('replaced', k, z, g.hex(), ry.hex())
                for k2 in K:                                            # sets of X as question to the parents of Y
                    if xr[k2] is None: continue
                    rp = ref(Y, 'par', 0, xr[k2]); g = ask(Y, 'par', 0, xr[k2]); cnt['replaced, parents'] += rp != xr[k2]
                    if rp is not None and g != rp: wrong('replaced, parents', k, k2, g.hex(), rp.hex())
        intact('replaced')
        # a complete set is replaced by one whose parents are not complete, and the other way round
        for _ in range(40):
            obj(X, LX, ms, at, h=dup(ms, True)); S = {x: ref(X, 'geo', x) for x in MK}
            if None in S.values(): continue
            full = {x: ref(X, 'par', 0, S[x]) == S[x] for x in MK}; A_ = [x for x in MK if full[x]]; B_ = [x for x in MK if not full[x]]; ns = 2 if t > 96 else 3
            if not A_ or not B_ or len(set(S.values())) < 3: continue
            for p, q in ((A_, B_), (B_, A_)):
                x, y = R.choice(p), R.choice(q); mid = [z for z in MK if z not in (x, y)][:ns - 1]; clear(); [ask(X, 'geo', z) for z in [x] + mid + [y]]; cnt['set replaced'] += 1
                for u in (S[x], S[y]):
                    g = ask(X, 'par', 0, u); rp = ref(X, 'par', 0, u)
                    if rp is not None and g != rp: wrong('set replaced', hex(x), hex(y), g.hex(), rp.hex())
            break
        # objects with exactly so many bones
        for want in (1, 2, 95, 96, 97, 98, 127, 128, 129, 191, 192):
            for _ in range(400):
                q = []; left = want
                while left and len(q) < 6: c = [k for k in by if k <= left]; k = left if left in by and (R.random() < .5 or len(q) == 5) else R.choice(c); q.append(R.choice(by[k])); left -= k
                if not left: break
            if left: continue
            obj(X, LX, q, attach(q), h=dup(q)); clear()
            for z in range(2):
                for k in [('hit', 0)] + [('geo', x) for x in MK[:4]]:
                    rx = ref(X, *k); g = ask(X, *k); cnt['exactly %d bones' % want] += bool(rx) and any(rx)
                    if rx is not None and g != rx: wrong('exactly %d bones' % want, k, g.hex(), rx.hex())
                    rp = ref(X, 'par', 0, rx) if rx else None; g = ask(X, 'par', 0, rx) if rx else None
                    if g != rp: wrong('exactly %d bones, parents' % want, k, g.hex(), rp.hex())
            intact('exactly %d bones' % want)
        # sets whose parents are not complete
        for rr in range(3):
            obj(X, LX, ms, at, h=dup(ms, True)); clear(); S = [ref(X, 'hit')] + [ref(X, 'geo', x) for x in MK[:5]]; S = [x for x in S if x]
            if len(S) == 6:
                for i, k in enumerate([('hit', 0)] + [('geo', x) for x in MK[:5]]):
                    ask(X, *k)
                    for u in S + [bytes(x | y for x, y in zip(S[0], z)) for z in S]:
                        rp = ref(X, 'par', 0, u); cnt['full'] += rp != u; g = ask(X, 'par', 0, u)
                        if rp is not None and g != rp: wrong('full', g.hex(), rp.hex())
                    if t < 128:                                            # a bone behind the last one that is kept, words 4 to 6
                        u = bytearray(S[i]); u[4 * w + R.randrange(24 - 4 * w)] |= 1 << R.randrange(8)
                        if int.from_bytes(u, 'big') >> 192 - t << 192 - t == int.from_bytes(u, 'big'):
                            pass
                        rp = ref(X, 'par', 0, bytes(u)); g = ask(X, 'par', 0, bytes(u)); cnt['count'] += 1
                        if rp is not None and g != rp: wrong('count', g.hex(), rp.hex())
            intact('full')
        if stop and sum(bad.values()) >= stop: break
    m.close(); return cnt, bad
if __name__ == '__main__':
    a = sys.argv; t = time.time(); c, bad = run(a[1], int(a[2]) if len(a) > 2 else 1, int(a[3]) if len(a) > 3 else 60, 'r20c' if 'r20c' in a else 'fire'); print(a[1].split('wf1/')[-1], 'pairs with other answers', dict(sorted(c.items())), 'WRONG' if bad else 'all right', dict(bad), '%.0f s' % (time.time() - t))
