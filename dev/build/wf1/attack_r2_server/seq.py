"""seq.py file.S seed steps [snap] [ik] [quiet]: long random sequences on real and artificial objects. Every step changes something the way the game can do it, then asks pb_hit / pb_geo / pb_par / pb_both of the new code and
the original functions from the same state of the memory: answer, all other memory (object, state of the inverse kinematics ..), kept registers and the stack above must be equal.
Artificial objects: 1 to 8 real models, 1 to 192 bones (often exactly 95, 96, 97, 127, 128, 129), all six words of hidden bones, models switched off, other attach bones, other dup strings, exchanged models at the same address."""
import sys, os, struct, random, time, collections; os.environ['BUILD'] = 'bo3zmt35s'; os.environ['OPENBLAS_NUM_THREADS'] = '1'; D = '@BO3@/build/wf1/attack_r2_server/'; sys.path[:0] = [D + 'ppc', '@BO3@/src']; import ppcrun
AT, WK, AIK = 0xd3ee00, 0x2c96600, 0xd43000; M = 0xffffffff; WSZ = 8576
def build(src, defs, at, name):
    A = sys.argv; sys.argv = ['x', D + 't/x']; import partlive as PL; sys.argv = A; PL.O = D + 't/'; return PL.build('t_%s%d' % (name, os.getpid()), [src], defs, at)
def run(src, seed, steps, snap='fire', ik=False, stop=0, say=True, ikfile=None, wsz=WSZ, budget=1e9):
    R = random.Random(seed); m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.option('strict', 1); m.option('cleanstack', 1); m.thread('server'); m.map(0xd30000, 0x20000)
    b, sym = build(src, {'WORK': WK}, AT, 'sq') if isinstance(src, str) else src; assert AT + len(b) <= AIK; m.write(AT, b); w0 = m.r32(0x68c7cc); assert w0 == 0xf821ff61; w1 = w0
    if ik: bi, si = build(ikfile or D + 'final/ik.S', {}, AIK, 'si'); m.write(AIK, bi); w1 = 0x48000000 | (si['ik_ask'] - 0x68c7cc) & 0x3fffffc
    m.map(0x40000000, 0x40000); m.write(WK, bytes(wsz)); OBJ, LST, STATE, OUT = 0x40001000, 0x40010000, 0x40020000, 0x40000400; m.keep()
    real = []
    for e in range(1024):
        for a in (m.call(0x5b8b04, e).r3 & M, m.call(0x5b91c8, e, 0).r3 & M):
            if a and m.read(a + 154, 1)[0]: real.append((a, e))
    m.reset(); states = [x for x in (m.r32(a + 4) for a, e in real) if x]
    P = 0x12c71f0; mdl = []; by = collections.defaultdict(list)
    for i in range(1884):
        a = P + 196 * i; q = m.read(a, 196); nb = q[188]
        if nb and struct.unpack_from('>I', q, 0)[0] and nb <= 192: mdl.append((a, nb)); by[nb].append(a)
    bones = dict(mdl)
    # string table with room for own dup strings
    T = m.r32(0x10e17a4); own = 0x40100000; m.map(own, 65536 * 20 + 4096)
    for i in range(0, 65536 * 20, 4096):
        if m.mapped(T + i, 4096): m.write(own + i, m.read(T + i, 4096))
    m.w32(0x10e17a4, own); m.keep(); nextdup = [0x9000]; dups = {}
    def dkey(ms, at): ms = tuple(ms); return (ms, tuple(at)) if hash(ms) & 3 == 0 else (ms, ())            # the same text (and handle) for other attach bones, as long as the duplicate bones are the same
    def dupstr(ms, at):
        """a pure function of models and attach bones, like in the game: duplicate bones of the models behind the first (24 bytes of bits), then pairs (bone, parent)"""
        k = dkey(ms, at); r = random.Random(hash(k)); first = bones[ms[0]]; tot = sum(bones[x] for x in ms); prs = {}
        if len(ms) > 1 and tot > first:
            for _ in range(r.choice((0, 0, 1, 3, 8, 20))): x = r.randrange(first, tot); prs[x] = r.randrange(x)
        bits = [0] * 6
        for x in prs: bits[x >> 5] |= 0x80000000 >> (x & 31)
        return struct.pack('>6I', *bits) + b''.join(struct.pack('>HH', x, y) for x, y in sorted(prs.items())) + struct.pack('>HH', 0xffff, 0)
    def newdup(ms, at):
        k = dkey(ms, at)
        if k in dups and R.random() < .97: return dups[k]
        h = nextdup[0]; nextdup[0] += 8
        if nextdup[0] > 0xfff0: nextdup[0] = 0x9000; dups.clear(); h = 0x9000
        s = dupstr(ms, at); m.write(own + h * 20 + 4, s); dups[k] = h; return h
    def hide(nb):
        z = R.random()
        if z < .35: return [0] * 6
        if z < .6: x = R.choice([95, 96, 97, 127, 128, 63, 64, 31, 32, 0, nb - 1, nb, R.randrange(192)]) % 192; return [0x80000000 >> (x & 31) if i == x >> 5 else 0 for i in range(6)]
        if z < .85: return [R.getrandbits(32) & R.getrandbits(32) & R.getrandbits(32) for _ in range(6)]
        return [R.getrandbits(32) for _ in range(6)]
    def models():
        z = R.random(); want = R.choice([95, 96, 97, 127, 128, 129, 112, 104]) if z < .45 else R.randrange(1, 193) if z < .6 else 0
        for _ in range(200):
            n = R.choice((1, 1, 2, 3, 4, 4, 5, 5, 6, 6, 6, 7, 8)); ms = []; t = 0
            for i in range(n):
                left = (want or 150) - t; c = [k for k in (left,) if i == n - 1 and want and k in by] or [k for k in (R.choice(mdl)[1] for _ in range(4)) if k <= max(left, 1)]
                if not c: break
                a = R.choice(by[c[0]]); ms.append(a); t += c[0]
            if len(ms) == n and (not want or t == want): return ms, t
        return [mdl[0][0]], mdl[0][1]
    objs = []; desc = {}
    def make(i):
        a = OBJ + 0x100 * i; ms, t = models(); at = [0xffff]; s = bones[ms[0]]
        for x in ms[1:]: at.append(R.choice((R.randrange(s), R.randrange(s), 0xffff, 0))); s += bones[x]
        put(a, ms, at, t); return a
    nl = [0]
    def put(a, ms, at, t, h=None):
        l = LST + 0x40 * (nl[0] % 0x400); nl[0] += 1; m.write(l, struct.pack('>%dI%dH' % (len(ms), len(at)), *ms, *at)); q = bytearray(R.getrandbits(8) if R.random() < .3 else 0 for _ in range(160)); fl = R.choice((1, 0, 0x81, 0x80, 9, 8, 0x19, 0x18))
        struct.pack_into('>II', q, 4, R.choice(states) if states and R.random() < .3 else 0, l); struct.pack_into('>6I', q, 12, *(h or hide(t))); struct.pack_into('>H', q, 128, newdup(ms, at)); struct.pack_into('>I', q, 132, R.getrandbits(len(ms)) if R.random() < .3 else 0)
        struct.pack_into('>H', q, 148, R.choice((0, 0, 1, R.randrange(1, 1025), 1025))); struct.pack_into('>HBBH', q, 152, t, len(ms), R.choice((0, 255)), fl); m.write(a, bytes(q)); desc[a] = [ms, at, t]
    for i in range(24): objs.append(make(i))
    MASKS = (0x2806831, 1, 0x10, 0x11, 0x281, M, 0x2000000, 0x800, 0x2000); cnt = collections.Counter(); bad = 0; swapped = []; T0 = time.time(); inside = lambda a: WK <= a < WK + wsz
    m.w32(0x68c7cc, w1); m.keep()
    for s in range(steps):
        if time.time() - T0 > budget: break
        if R.random() < .3: a, _ = R.choice(real); fresh = False
        else: a = R.choice(objs); fresh = True
        z = R.random()
        if fresh:
            ms, at, t = desc[a]; i = objs.index(a)
            if z < .12: make(i)
            elif z < .3: m.w32(a + 12, *hide(t))
            elif z < .335: h_ = list(m.r32(a + 12, 6)); i_, j_ = R.sample(range(4 if t > 96 else 3), 2); h_[i_], h_[j_] = h_[j_], h_[i_]; m.w32(a + 12, *h_)       # the same sum: the same hash value
            elif z < .36: j = R.randrange(6); m.w32(a + 12 + 4 * j, m.r32(a + 12 + 4 * j) ^ 1 << R.randrange(32))
            elif z < .42: m.w32(a + 132, R.getrandbits(8) if R.random() < .5 else 0)
            elif z < .5 and len(ms) > 1:                               # one model less, exchanged by another one with the same number of bones, or hanging on another bone
                y = R.random(); ms = list(ms); at = list(at); j = R.randrange(1, len(ms))
                if y < .3: del ms[j:]; del at[j:]
                elif y < .7: ms[j] = R.choice(by[bones[ms[j]]])
                else: at[j] = R.choice((0xffff, 0, R.randrange(bones[ms[0]]), R.randrange(bones[ms[0]])))
                rest = m.read(a + 132, 4); put(a, ms, at, sum(bones[x] for x in ms), list(m.r32(a + 12, 6)) if R.random() < .85 else None)
                if y >= .7 and R.random() < .8: m.write(a + 132, rest)
            elif z < .56: o2 = R.choice(objs); m.write(a, m.read(o2, 160)); desc[a] = list(desc[o2])           # the twin of the client: the same key
            elif z < .58: m.w32(a + 156, R.choice((0x10000, 0x810000, 0x90000, 0x190000, 0)) | R.getrandbits(8))
        elif z < .1: m.w32(a + 12, *[x & y for x, y in zip(m.r32(a + 12, 6), hide(M))] if R.random() < .5 else hide(m.r32(a + 152) >> 16))
        if z > .995:                                                    # a new map: two models with the same number of bones change their places
            x = R.choice(mdl); c = [y for y in by[x[1]] if y != x[0]]
            if c: y = R.choice(c); p, q = m.read(x[0], 196), m.read(y, 196); m.write(x[0], q); m.write(y, p); cnt['models exchanged'] += 1
        if .97 < z < .975: m.w32(WK + 4, 1)                             # somebody else holds the lock
        elif .975 < z < .985: m.w32(WK + 4, 0)
        if z > .98 and z < .99: m.w32(0x22c7bcc, m.r32(0x22c7bcc) + R.choice((16, 33, 50)))                    # the next picture
        t = m.r32(a + 152) >> 16; rb = lambda: struct.pack('>6I', *[(lambda w, k: w & (M << (32 - k) & M if k < 32 else M) if k > 0 else 0)(R.getrandbits(32) & R.getrandbits(32), t - 32 * j) for j in range(6)]); last = {}
        for _ in range(R.choice((1, 2, 2, 3))):
            kind = R.choice(('hit', 'hit', 'geo', 'geo', 'geo', 'par', 'par', 'both')); mask = R.choice(MASKS) if R.random() > .03 else 0; bits = b''
            if kind in ('par', 'both'):
                m.keep(); H = []
                for f, x in (('.o_hit', (a, OUT)), ('.o_geo', (a, mask or 1, OUT))): r = m.call(sym[f], *x, check=False); H.append(m.read(OUT, 24)); m.reset()
                bits = R.choice((H[0], H[1], bytes(x | y for x, y in zip(*H)), rb(), bytes(x | y for x, y in zip(H[1], rb()))))
                if R.random() < .1: q = bytearray(bits); q[R.randrange(12, 24)] |= 1 << R.randrange(8); bits = bytes(q)                     # a bone behind the last word that is kept
            m.write(OUT, bits + bytes([0xcd] * 8) if bits else bytes([0xcd] * 32)); m.keep(); arg = (a, mask, OUT) if kind == 'geo' else (a, OUT); res = []
            for new in (0, 1):
                m.reset(); m.w32(0x68c7cc, w1 if new else w0)
                if new or kind != 'both': r = m.call(sym[{'hit': '.pb_hit', 'geo': '.pb_geo', 'par': '.pb_par', 'both': '.pb_both'}[kind] if new else {'hit': '.o_hit', 'geo': '.o_geo'}.get(kind, None)] if new or kind != 'par' else 0x633204, *arg, check=False)
                else:                                                   # both: the answer is bits | hit locations, nothing when the inverse kinematics is active
                    r = m.call(0x68c7cc, a, check=False); m.write(OUT + 64, bytes(24))
                    if r.ok and not r.r3 & M: R1 = m.call(sym['.o_hit'], a, OUT + 64, check=False); r = R1; q = bytes(x | y for x, y in zip(bits, m.read(OUT + 64, 24))); m.poke(OUT, q)
                ch = [(x, n) for x, o, n in m.changed() if not (inside(x) or OUT + 64 <= x < OUT + 96 or 0x68c7cc == x)]; res.append((r.stop, m.read(OUT, 32), ch, r.abi if r.ok else None))
            cnt[kind] += 1
            if res[0][0] != 'ret': cnt['original does not return: ' + res[0][0]] += 1; m.reset(); break                                    # nothing to compare: the original function itself crashes on this object
            if res[0][:3] != res[1][:3] or res[1][3]:
                bad += 1; cnt['wrong ' + kind] += 1
                if say and bad < 5: q = m.read(a, 160); print('WRONG step', s, kind, hex(a), 'mask %x' % mask, 'models', q[154], 'bones', t, 'hide', q[12:36].hex(' ', 4), 'bits', bits.hex(' ', 4), '\n  original', res[0][0], res[0][1].hex(' ', 4), '\n  new     ', res[1][0], res[1][1].hex(' ', 4), 'registers', res[1][3], 'memory', [(hex(x), n.hex()) for x, n in res[0][2]][:4], [(hex(x), n.hex()) for x, n in res[1][2]][:4])
                if stop and bad >= stop: m.close(); return cnt, bad
            m.keep()
        if s % 400 == 399: m.w32(WK + 4, 0)
    c = m.read(WK, wsz); used = sum(any(c[128 + 4 * i:132 + 4 * i]) for i in range(64)); cnt['places used'] = used; m.close(); return cnt, bad
if __name__ == '__main__':
    a = sys.argv; t = time.time(); c, bad = run(a[1], int(a[2]), int(a[3]), 'r20c' if 'r20c' in a else 'fire', 'ik' in a); print(a[1].split('wf1/')[-1], 'seed', a[2], 'WRONG' if bad else 'equal', bad, dict(c), '%.0f s' % (time.time() - t))
