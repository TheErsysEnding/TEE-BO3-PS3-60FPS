"""races.py file.S [seed] [cases] [quick] [weak] [only=name,name]: two and three threads inside pb_hit / pb_geo / pb_par / pb_both, objects of the same set (own interpreter copy ppc/).
Threads are stopped in front of every access to the table (and to the object / the word of the inverse kinematics where these change): first all schedules with three changes, then random ones;
weak: the random ones with weakly ordered memory. Every schedule: answers of all threads, lock free, afterwards every question for every object of the case once more; right = the original functions alone."""
import sys, os, struct, random, time, collections; os.environ['BUILD'] = 'bo3zmt35s'; os.environ['OPENBLAS_NUM_THREADS'] = '1'; D = '@BO3@/build/wf1/attack_r2_server/'; sys.path[:0] = [D + 'ppc', '@BO3@/src']; import ppcrun
AT, WK, IKW = 0xd3ee00, 0x2c96600, 0x40003000; M = 0xffffffff
def machine(src, snap='fire', extra=None):
    A = sys.argv; sys.argv = ['x', D + 't/x']; import partlive as PL; sys.argv = A; PL.O = D + 't/'
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.option('strict', 1); m.map(0xd30000, 0x20000); m.thread('server')
    b, sym = PL.build('t_rc%d' % os.getpid(), [src], {'WORK': WK}, AT) if isinstance(src, str) else src; m.write(AT, b); m.w32(0x68c7cc, 0x3c804000, 0x60843000, 0x80840000, 0xa0a3009c, 0x54a50631, 0x7c832378, 0x4d820020, 0x38600000, 0x4e800020)   # 68c7cc: word IKW, flag 128 of the object = 0:  lis 4;ori 4;lwz 4,0(4);lhz 5,156(3);rlwinm. 5,5,0,24,24;mr 3,4;beqlr;li 3,0;blr
    m.w32(0x68b7c0, 0x80a40004, 0x60a50011, 0x90a40004, 0x4e800020)                                                                              # 68b7c0 (bones for the feet): bits |= 0x11 in word 1
    m.map(0x40000000, 0x20000); m.w32(0x40003100, 0x90830000, 0x90a30004, 0x90c30008, 0x4e800020); m.w32(0x40003200, 0x90830000, 0x60000000, 0x60000000, 0x4e800020)       # small threads: stw 4,0(3); stw 5,4(3); stw 6,8(3)  /  one word
    m.write(WK, bytes(8576)); return m, sym
def hashof(m, o):
    q = m.read(o, 160); n = q[154]; L = m.r32(struct.unpack_from('>I', q, 8)[0], n) if n > 1 else (m.r32(struct.unpack_from('>I', q, 8)[0]),); h = struct.unpack_from('>4I', q, 12); nb, = struct.unpack_from('>H', q, 152); s = sum(h[:3]) + (h[3] if nb > 96 else 0) & M
    for x in L: s = ((s << 3 | s >> 29) & M) + x & M
    return s * 0x85ebca6b & M | 1
class Case:
    def __init__(s, m, sym): s.m = m; s.sym = sym
    def ref(s, o, kind, mask=0, bits=None):
        m = s.m; O2 = 0x40004000; m.write(O2, bytes(32) if bits is None else bits + bytes(8)); f, a = {'hit': (s.sym['.o_hit'], (o, O2)), 'geo': (s.sym['.o_geo'], (o, mask, O2)), 'par': (0x633204, (o, O2))}[kind]; m.call(f, *a); r = m.read(O2, 24); m.reset(); return r
    def th(s, o, kind, mask, out, stack, alt, bits=None):
        """registers of a thread + allowed answers; the buffer is filled in the start state"""
        m = s.m; m.write(out, bytes([0xcd] * 32) if bits is None else bits + bytes(8)); f, a = {'hit': ('.pb_hit', (o, out)), 'geo': ('.pb_geo', (o, mask, out)), 'par': ('.pb_par', (o, out)), 'both': ('.pb_both', (o, out))}[kind]
        return m.start(s.sym[f], a, regs={'r1': stack}), out, 24, sorted(set(alt))
def main(src, seed, cases, quick=False, verbose=True, snap='fire', stop=False, names=None, weak=False, rounds=None, shownmax=6, log=False, trace=0):
    R = random.Random(seed); m, sym = machine(src, snap); C = Case(m, sym); tot = collections.Counter(); T = time.time(); shown = 0
    S = [0x40010000, 0x40014000, 0x40018000, 0x4001c000]; OUTS = [0x40005000 + 64 * i for i in range(64)]
    Z = [a for a in [m.call(0x5b8b04, e).r3 & M for e in range(1024)] if a]; m.reset(); Z = [a for a in Z if 60 < m.r32(a + 152) >> 16 <= 128 and 0 < m.read(a + 154, 1)[0] <= 6]; small = [a for a in Z if m.r32(a + 152) >> 16 <= 96]; big = [a for a in Z if m.r32(a + 152) >> 16 > 96]
    kinds = names or ['samekey', 'sameset', 'sametag', 'evict', 'setreplace', 'three', 'object', 'object4', 'ik', 'both', 'par', 'parset', 'parevict']
    for c in range(cases):
        name = kinds[c % len(kinds)]; base = R.choice(big if R.random() < .5 or name == 'object4' else small); body = bytearray(m.read(base, 160)); nb = struct.unpack_from('>H', body, 152)[0]; body[156:158] = b'\0\0'; h0 = [R.getrandbits(32) & R.getrandbits(32) & R.getrandbits(32) if R.random() < .5 else 0 for _ in range(4 if nb > 96 else 3)]; m.write(IKW, bytes(4)); m.write(WK, bytes(8576))
        def obj(at, h): b = bytearray(body); struct.pack_into('>%dI' % len(h), b, 12, *h); m.write(at, bytes(b)); return at
        A = obj(0x40001000, h0); ha = hashof(m, A); sA = ha >> 16 & 15
        def twin(at, tag=False):
            while 1:
                h = list(h0); d = 1 << R.randrange(32) if R.random() < .5 else R.getrandbits(32)
                if tag: i, j = R.sample(range(len(h)), 2); h[i] = h[i] + d & M; h[j] = h[j] - d & M
                else: i = R.randrange(len(h)); h[i] ^= d
                if h == h0: continue
                o = obj(at, h); x = hashof(m, o)
                if (x == ha) == tag and x >> 16 & 15 == sA: return o
        B = twin(0x40001100, name == 'sametag' or R.random() < .3) if name != 'samekey' else obj(0x40001100, h0); X = [twin(0x40001200 + 0x100 * i, R.random() < .3) for i in range(5)]
        MK = R.sample([0x2806831, 1, 0x10, 0x11, 0x281, 0x800, 0x2000], 5); q = lambda o: [('hit', 0)] + [('geo', k) for k in MK]
        ref = {(o, k, mk): C.ref(o, k, mk) for o in (A, B) for k, mk in q(o)}; OR = lambda *b: bytes(x | y for x, y in zip(b[0], b[1]))
        def pre(L):                                             # questions before the test: fill the table (start state)
            for o, k, mk in L: m.call(sym['.pb_hit' if k == 'hit' else '.pb_geo'], o, *((mk, OUTS[60]) if k == 'geo' else (OUTS[60],)))
            m.keep()
        ka, kb = R.choice([('hit', 0), ('geo', MK[0])]), R.choice([('hit', 0), ('geo', MK[0]), ('geo', MK[1])]); extra = []; g = None; watch = [(WK, 8576)]
        if name in ('samekey', 'sameset', 'sametag'): pre([(R.choice((A, B)), *R.choice(q(A)))] * R.randrange(2) + [(x, 'hit', 0) for x in X[:R.randrange(5)]])
        elif name == 'evict': L = [(x, 'hit', 0) for x in X[:3]]; L.insert(R.randrange(4), (A, *ka)); pre(L); w = next(i for i, x in enumerate(L) if x[0] == A); m.w32(WK + 28, w if R.random() < .8 else R.randrange(4)); m.keep()
        elif name == 'setreplace': B = A; pre([(A, 'hit', 0), (A, 'geo', MK[0]), (A, 'geo', MK[1])] + ([(A, 'geo', MK[2])] if nb <= 96 else [])); ka = ('geo', MK[0]); kb = ('geo', MK[3])
        elif name in ('object', 'object4'): pre([(A, *ka)] * R.randrange(2) + [(B, *ka)] * R.randrange(2))
        elif name in ('ik', 'both'): pre([(A, *ka)] * R.randrange(2) if name == 'both' else [])
        if name in ('samekey', 'sameset', 'sametag', 'evict', 'setreplace'):
            t0 = C.th(A, *ka, OUTS[0], S[0], [ref[(A, *ka)]]); t1 = C.th(B, *kb, OUTS[1], S[1], [ref[(B, *kb)]]); th = [t0, t1]
        elif name == 'three':
            pre([(x, 'hit', 0) for x in X[:R.randrange(5)]]); kc = R.choice([('hit', 0), ('geo', MK[1])]); o2 = R.choice((A, B)); th = [C.th(A, *ka, OUTS[0], S[0], [ref[(A, *ka)]]), C.th(B, *kb, OUTS[1], S[1], [ref[(B, *kb)]]), C.th(o2, *kc, OUTS[2], S[2], [ref[(o2, *kc)]])]
        elif name in ('object', 'object4'):                     # somebody hides a bone of A (one word) while A is asked
            i = 3 if name == 'object4' else R.randrange(len(h0)); lim = nb - 32 * i; bitpos = [b for b in range(min(32, max(lim, 1)))]; w = h0[i] ^ (0x80000000 >> R.choice(bitpos)); h1 = list(h0); h1[i] = w; N = obj(0x40001700, h1); m.keep(); r2 = C.ref(N, *ka); th = [C.th(A, *ka, OUTS[0], S[0], [ref[(A, *ka)], r2]), (m.start(0x40003200, (A + 12 + 4 * i, w), regs={'r1': S[1]}), 0, 0, [])]; extra = [(N, k, mk, C.ref(N, k, mk)) for k, mk in q(A)]
        elif name == 'ik':                                      # the decision changes to "active" in the middle and back
            r1 = ref[(A, *ka)]; r2 = bytearray(r1); x, = struct.unpack_from('>I', r2, 4); struct.pack_into('>I', r2, 4, x | 0x11); m.w32(IKW, 1); m.keep(); r3 = C.ref(A, *ka); m.w32(IKW, 0); m.keep()
            on = (m.start(0x40003200, (IKW, 1), regs={'r1': S[1]}), 0, 0, []); off = (m.start(0x40003200, (IKW, 0), regs={'r1': S[2]}), 0, 0, []); th = [C.th(A, *ka, OUTS[0], S[0], [r1, r3])] + ([on, off] if R.random() < .5 else [on])
        elif name == 'both':
            g = ref[(A, 'geo', MK[0])]; th = [C.th(A, 'both', 0, OUTS[0], S[0], [OR(g, ref[(A, 'hit', 0)])], bits=g), C.th(B, *kb, OUTS[1], S[1], [ref[(B, *kb)]])]
        elif name in ('parset', 'parevict'):                    # the entry pb_par is just reading gets another content / is thrown out
            ns = 2 if nb > 96 else 3; L = [(A, 'hit', 0)] + [(A, 'geo', MK[i]) for i in range(ns)]
            if name == 'parset': pre(L); B = A; kb = ('geo', MK[3]); g = OR(ref[(A, 'hit', 0)], ref[(A, 'geo', MK[0])]) if R.random() < .5 else ref[(A, 'geo', MK[0])]
            else:
                L2 = [(x, 'hit', 0) for x in X[:3]]; w = R.randrange(4); L2[w:w] = L; pre(L2); m.w32(WK + 28, w); m.keep(); g = ref[(A, 'hit', 0)] if R.random() < .5 else ref[(A, 'geo', MK[0])]
            if R.random() < .7:                                 # words of the old and of the new content mixed: what a reader without protection would take for a complete set
                n_ = ref[(B, *kb)]; o_ = ref[(A, 'geo', MK[0])]; mix = []
                for h_ in (bytes(24), ref[(A, 'hit', 0)]):
                    for k_ in range(1, 15): mix.append(b''.join(bytes(x | y for x, y in zip((n_ if k_ >> i & 1 else o_)[4 * i:4 * i + 4], h_[4 * i:4 * i + 4])) for i in range(6)))
                bad_ = [x for x in dict.fromkeys(mix) if C.ref(A, 'par', 0, x) != x]; tot['incomplete mixtures'] += bool(bad_); g = R.choice(bad_ or mix)
            th = [C.th(A, 'par', 0, OUTS[0], S[0], [C.ref(A, 'par', 0, g)], bits=g), C.th(B, *kb, OUTS[1], S[1], [ref[(B, *kb)]])]
        elif name == 'par':
            pre([(A, *ka), (A, 'geo', MK[0])][:R.randrange(3)] + [(x, 'hit', 0) for x in X[:R.randrange(5)]]); g = R.choice([ref[(A, 'hit', 0)], ref[(A, 'geo', MK[0])], OR(ref[(A, 'hit', 0)], ref[(A, 'geo', MK[0])]), bytes(a & b for a, b in zip(ref[(A, 'hit', 0)], struct.pack('>6I', *[R.getrandbits(32) for _ in range(6)])))]); th = [C.th(A, 'par', 0, OUTS[0], S[0], [C.ref(A, 'par', 0, g)], bits=g), C.th(B, *kb, OUTS[1], S[1], [ref[(B, *kb)]])]
        ver = []
        for o in (A, B):
            for k, mk in q(o):
                if name.startswith('object') and o == A: continue
                if name == 'ik': continue                        # inverse kinematics may be on at the end: asked below with a copy that has it switched off
                ver.append(C.th(o, k, mk, OUTS[10 + len(ver)], S[3], [ref[(o, k, mk)]]))
        for N, k, mk, r in extra: ver.append(C.th(N, k, mk, OUTS[10 + len(ver)], S[3], [r]))
        if name.startswith('object'):
            O = obj(0x40001800, h0)
            for k, mk in q(A): ver.append(C.th(O, k, mk, OUTS[10 + len(ver)], S[3], [ref[(A, k, mk)]]))
        if name == 'ik':
            body[156:158] = b'\0\x80'; O = obj(0x40001800, h0); body[156:158] = b'\0\0'
            for k, mk in q(A): ver.append(C.th(O, k, mk, OUTS[10 + len(ver)], S[3], [ref[(A, k, mk)]]))
        m.keep(); t0_ = time.time(); info = ''
        if name.startswith('object'): watch.append((A, 160))
        if name == 'ik': watch.append((IKW, 8))
        rn = rounds or (3000 if quick else 20000); T_ = [(0, {})] * (not quick and not weak) + [(1, dict(sched=rn, seed=seed * 1000 + c))] + ([(1, dict(sched=rn, seed=seed * 1000 + c, weak=1))] if weak else [])
        for mode, kw in T_:
            r = m.race(th, ver, mode=mode, lock=WK + 4, watch=watch, versions=(WK + 384, 64), **kw); info += ' %s %d in %.1f s,' % ('all' if not mode else 'weak' if 'weak' in kw else 'random', r['n'], time.time() - t0_); t0_ = time.time(); tot['schedules'] += r['n']; tot['wrong'] += r['bad']; tot['instructions'] += r['ins']; tot[name] += r['n']; tot['wrong ' + name] += r['bad']
            if r['bad'] and shown < shownmax and verbose: shown += 1; print('WRONG', name, 'mode', mode, 'weak' if 'weak' in kw else '', 'bones', nb, ka, kb, 'lengths', r['len'], r['bad'], 'of', r['n'], r['kinds'], r['first'][:420])
            if r['bad'] and trace and mode: q = int(r['first'].split('schedule ')[1].split(' ')[0]); kw = dict(kw); print(m.race(th, ver, mode=mode, lock=WK + 4, watch=watch, versions=(WK + 384, 64), trace=q + 1, **kw)['first'][-trace:]); m.close(); return tot
            if r['bad'] and stop: m.close(); return tot
        if log: print(' ', name, 'bones', nb, ka, kb, 'accesses', r['len'], 'instructions', r['instr'], info, flush=True)
    m.close(); tot['seconds'] = int(time.time() - T); return tot
if __name__ == '__main__':
    a = sys.argv[2:]; num = [int(x) for x in a if x.isdigit()]; only = [x[5:].split(',') for x in a if x.startswith('only=')]
    t = main(sys.argv[1], num[0] if num else 1, num[1] if len(num) > 1 else 11, 'quick' in a, weak='weak' in a, names=only[0] if only else None, log='log' in a, trace=max([int(x[6:]) for x in a if x.startswith('trace=')] or [0]), snap='r20c' if 'r20c' in a else 'fire'); print(sys.argv[1].split('wf1/')[-1], {k: v for k, v in t.items() if v or k == 'wrong'})
