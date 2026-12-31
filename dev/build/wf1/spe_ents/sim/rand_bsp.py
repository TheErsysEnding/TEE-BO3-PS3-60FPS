"""rand_bsp.py snap image.bin variants [seed] [elf] [jobname]: r_add_bsp / r_add_bsp_sun old against new
 variants = the jobs of the picture, one to three times one behind the other, with and without loading the program, with random visibility bits, keys, lights, first and last surface, both kinds of picture;
 the new program runs with LATE transfers and rubbish in the local store; all bytes of the main memory and the order of the atomics must be equal"""
import sys, random, struct, collections, subprocess; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, img, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1; elf = sys.argv[5] if len(sys.argv) > 5 else ''; JN = sys.argv[6] if len(sys.argv) > 6 else 'r_add_bsp'; random.seed(seed)
S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; NEW = 0x41200000; b = open(img, 'rb').read(); m.map(NEW, 0x100000); m.write(NEW, b); J = []; SUN = JN.endswith('sun'); START = [None]
class Done(Exception): pass
def spu(j, prog, size, a):
    if S.name(j) != JN: return real(j, prog, size, a)
    J.extend([j] + [k for k in S.jobs if S.name(k) == JN]); raise Done
S.spu = spu
try: S.picture()
except Done: pass
m.call(SPUOPT, 13, 1); S.spudepth = 0; A = JOBAT + 0x80 * 40; U = lambda a: m.r32(a); ROOM = [0x40000]; G = 0x2552200; LOG = D + 'sim/out/spulog.bin'
def rd():
    L = open(LOG, 'rb').read(); return [struct.unpack_from('<8I', L, i) for i in range(0, len(L), 32)]
def go(j, new, ctx, warm, seq):
    m.write(A, j.b); m.call(SPUOPT, 6, warm); S.spudepth = ctx; x = struct.unpack('>32I', j.b); m.call(SPUOPT, 11, int(new))
    if new: m.call(SPUOPT, 10, 1, random.randrange(1, 1 << 30))
    if seq: m.call(SPUOPT, 1)
    try: r = real(j, NEW if new else x[0x78 // 4], len(b) if new else x[0x7c // 4], A)
    finally: S.spudepth = 0; m.call(SPUOPT, 10, 0, 0)
    L = None
    if seq: m.call(SPUOPT, 2); L = [(y[0], y[1], y[2]) for y in rd() if y[0] in (2, 3)]
    q = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); return r.r3 & 0xffffffff, q, L
UNDO = []
def poke(a, d): UNDO.append((a, m.read(a, len(d)))); m.write(a, d)
def p32(a, *v): poke(a, struct.pack('>%dI' % len(v), *[x & 0xffffffff for x in v]))
def pf(a, *v): poke(a, struct.pack('>%df' % len(v), *v))
def undo():
    for a, d in reversed(UNDO): m.write(a, d)
    UNDO.clear(); m.keep()
def same(x, y):
    d = {}
    for q, c in ((0, x), (1, y)):
        for ad, o, w in c:
            for i in range(len(w)):
                if o[i] != w[i]: d.setdefault(ad + i, [None, None])[q] = w[i]
    return len(d), [(k, v) for k, v in sorted(d.items()) if v[0] != v[1]]
def pair(j, wn, wo, seq):
    m.keep(); m.w32(S.spustat, *[0] * 20)
    try: r0, q0, l0 = go(j, 0, 1, wo, seq)
    except ppcrun.RunError as e: m.reset(); return None, str(e)[:160], 0, 0, 0
    c0 = m.changed(stack=True); m.reset(); r1, q1, l1 = go(j, 1, 0, wn, seq); c1 = m.changed(stack=True); n, d = same(c0, c1); m.reset()
    if seq and l0 != l1: d = d + [(0, ['order of the atomics', len(l0), len(l1)])]
    for a, o, w in c0: UNDO.append((a, bytes(o))); m.write(a, bytes(w))
    m.keep(); return n, d, r0 == r1, q0, q1
LO = 0x17000                                                                  # everything above is rubbish for the new program (the old one keeps nothing there but its stack)
W = U(G + 208) + 792; words = U(W + 44); first, last, f1, l1 = [U(W + k) for k in (8, 12, 16, 20)]; KEYS, BOX = U(W + 96), U(W + 88); BITSA = [U(W + k) for k in (60, 64, 68)]; print(sn, len(J), 'jobs', [['%x' % v for v in struct.unpack('>32I', j.b)[12:19]] for j in J], 'surfaces', first, last, f1, l1, 'words', words, 'keys %x boxes %x bits' % (KEYS, BOX), ['%x' % v for v in BITSA], 'two', m.read(G + 476, 1)[0])
V = sorted({struct.unpack('>32I', j.b)[12] for j in J}) if not SUN else []; STAT = collections.Counter(); T = [0, 0]; bad = runs = nb = 0; m.keep(); m.call(SPUOPT, 4); ALLK = m.read(KEYS, 8 * last); B0 = [m.read(a, 4 * words) for a in BITSA]
for v in V: print('view %x lights %d' % (v, U(v + 1808)), [struct.unpack('>4f', m.read(v + 400 + 352 * k + 32, 16)) + (m.read(v + 400 + 352 * k, 1)[0],) for k in range(4)])
for w_ in (0, 0): pair(J[0], w_, w_, False); undo()                              # both contexts exist from here on
m.call(SPUOPT, 4)
def bits():
    p = random.choice([0, .001, .01, .05, .2, .5, .95, 1]); out = []; run = 0; z = random.random() < .5
    for _ in range(words):
        if z and run <= 0 and random.random() < .1: run = random.randrange(1, 60)
        if run > 0: run -= 1; out.append(0); continue
        out.append(0xffffffff if p == 1 else sum(1 << k for k in range(32) if random.random() < p) if p < .3 else random.getrandbits(32) | (random.getrandbits(32) if p > .9 else 0))
    return struct.pack('>%dI' % words, *out), p
for v in range(N):
    if v:
        if random.random() < .75: d, p = bits(); poke(BITSA[0], d); STAT['share of visible surfaces %g' % p] += 1
        for q in (1, 2):
            if random.random() < .5: poke(BITSA[q], bits()[0])
        if random.random() < .5:                                              # keys of other surfaces, also long runs of one key
            k = bytearray(ALLK); i = 0
            while i < last:
                n = random.choice([1, 1, 2, 5, 40, 128, 129, 300]); s = random.randrange(last); n = min(n, last - i); k[8 * i:8 * (i + n)] = ALLK[8 * s:8 * s + 8] * n; i += n
            poke(KEYS, bytes(k)); STAT['other keys'] += 1
        for w in V:
            if random.random() < .8:
                p32(w + 1808, random.randrange(0, 5)); 
                for k in range(4):
                    s = random.randrange(last); c = struct.unpack('>6f', m.read(BOX + 96 * s + 68, 24)); r = random.choice([0., 10., 200., 1000., 5000.]); pf(w + 400 + 352 * k + 32, *[c[q] + random.random() * (c[q + 3] - c[q]) + random.choice([0, 0, random.gauss(0, 300)]) for q in range(3)], r); poke(w + 400 + 352 * k, bytes([random.choice([5, 1, 2, 4, 5])]))
                STAT['other lights'] += 1
        if random.random() < .5: p32(W + 8, random.randrange(first, last)); STAT['other first surface'] += 1
        if random.random() < .5: p32(W + 12, random.randrange(0, last + 1)); STAT['other last surface'] += 1
        if SUN and random.random() < .7: poke(U(W + 100), bits()[0]); STAT['other casters'] += 1
        if SUN and random.random() < .6: x = random.randrange(0, 31000); p32(W + 24, x); p32(W + 28, random.randrange(x, min(31200, x + random.choice([1, 64, 5000, 31200])) + 1)); STAT['other second range'] += 1
        if random.random() < .5: poke(G + 476, bytes([random.randrange(3)])); STAT['other kind of picture'] += 1
    JJ = J * random.choice([1, 1, 2, 3])
    for k, j in enumerate(JJ):
        warm = int(k > 0 or random.random() < .3)
        if not k: m.call(SPUOPT, 12, LO if warm else 0xd100, 0x3fb00, random.choice([0xa5, 0, 0xff, 0x7f, random.randrange(256)]))       # both start with the same rubbish; in a row everything stays as the job before left it
        n, d, ok, q0, q1 = pair(j, warm, warm, random.random() < .2)
        if n is None: STAT['old program stops: ' + d[:70]] += 1; break
        runs += 1; nb += n; T[0] += q0[0]; T[1] += q1[0]; STAT['rows without loading'] += warm
        if d or not ok: bad += 1; print('VARIANT %d job %d (row %d): %d bytes different of %d' % (v, j.nr, k, len(d), n), ['%x %s' % (a, w) for a, w in d[:6]]); break
    undo()
    if bad > 5: break
print('runs', runs, 'DIFFERENT', bad, 'changed bytes', nb, 'time old %.1f new %.1f ms' % (T[0] / 3.2e6, T[1] / 3.2e6), 'lowest byte of the stack %x' % ROOM[0]); print(dict(STAT))
if elf:
    m.call(SPUOPT, 4); P = {int(l.split()[0], 16) for l in open(D + 'sim/out/spuprof.txt')}; T_ = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'; q = lambda *a: subprocess.run(a, capture_output=True, text=True, encoding='latin1').stdout.split('\n')
    H = [(int(x.split(':')[0], 16), int(x.split(':')[1], 16)) for x in (sys.argv[7] if len(sys.argv) > 7 else '4ab0:50a4,40f8:41d8,71b0:7230').split(',')]; never = []
    for l in q(T_ + 'objdump.exe', '-d', elf):
        h = l.split(':')[0].strip()
        if '\t' not in l or not h or any(c not in '0123456789abcdef' for c in h): continue
        a = int(h, 16); t = l.split('\t')[-1] if len(l.split('\t')) < 4 else ' '.join(l.split('\t')[2:])
        if any(x <= a < y for x, y in H) and a not in P and not any(w in t for w in ('nop', 'stop', '.long')): never.append('%x %s' % (a, t.strip()))
    print('new instructions never run:', len(never), never[:40])
S.m.close()
