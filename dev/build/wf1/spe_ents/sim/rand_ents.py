"""rand_ents.py snap image.bin variants [seed]: r_sceneents_model old against new
 every variant = the jobs of the picture (one, two or three times one behind the other, with or without loading the program) with other positions, other light grids, probes with volumes, extra lights, ...
 the new program runs with LATE transfers (done only when the program waits for them, in random order, the target holds rubbish until then) and with rubbish in the local store; all bytes of the main memory must be equal"""
import sys, random, math, struct, collections; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, img, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1; random.seed(seed); JN = 'r_sceneents_model'
S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; NEW = 0x41200000; b = open(img, 'rb').read(); m.map(NEW, 0x100000); m.write(NEW, b); SCR = NEW + 0x20000; J = []
class Done(Exception): pass
def spu(j, prog, size, a):
    if S.name(j) != JN: return real(j, prog, size, a)
    J.extend([j] + [k for k in S.jobs if S.name(k) == JN]); raise Done
S.spu = spu
try: S.picture()
except Done: pass
m.call(SPUOPT, 13, 1); S.spudepth = 0; A = JOBAT + 0x80 * 40; U = lambda a: m.r32(a); ROOM = [0x40000]; FILL = (0x1f000, 0x3f000)
def go(j, new, ctx, warm):
    m.write(A, j.b); m.call(SPUOPT, 6, warm); S.spudepth = ctx; x = struct.unpack('>32I', j.b)
    m.call(SPUOPT, 11, int(new))
    if new: m.call(SPUOPT, 7, 0x31100, 0x3f000); m.call(SPUOPT, 10, 1, random.randrange(1, 1 << 30))
    try: r = real(j, NEW if new else x[0x78 // 4], len(b) if new else x[0x7c // 4], A)
    finally: S.spudepth = 0; m.call(SPUOPT, 10, 0, 0)
    if new: ROOM[0] = min(ROOM[0], m.call(SPUOPT, 8, 0x31100, 0x3f000).r3 & 0xffffffff)
    q = struct.unpack('>10Q', m.read(S.spustat, 80)); m.w32(S.spustat, *[0] * 20); return r.r3 & 0xffffffff, q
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
def pair(j, wn, wo):                                                          # both programs out of the same memory; the memory ends with the result of the old one
    m.keep(); m.w32(S.spustat, *[0] * 20)
    try: r0, q0 = go(j, 0, 1, wo)
    except ppcrun.RunError as e: m.reset(); return None, str(e)[:160], 0, 0, 0
    c0 = m.changed(stack=True); m.reset(); r1, q1 = go(j, 1, 0, wn); c1 = m.changed(stack=True); n, d = same(c0, c1); m.reset()
    for a, o, w in c0: UNDO.append((a, bytes(o))); m.write(a, bytes(w))
    m.keep(); return n, d, r0 == r1, q0, q1
G = 0x2552200; W = U(G + 208); PB = U(G + 180); x = struct.unpack('>32I', J[0].b)[12:]; ENTS, VIS, HD = x[6], x[7], 0x14f2140
H0 = struct.unpack('>18I', m.read(HD, 72)); nprobe, probes = U(PB), U(PB + 4)
print(sn, len(J), 'jobs; grid header', ' '.join('%x' % v for v in H0), '; probes', nprobe, 'at %x' % probes, 'flag of the extra lights', m.read(G + 476, 1)[0])
mins = [struct.unpack_from('>H', m.read(HD + 4, 12), 2 * i)[0] for i in range(6)]; print('grid from', mins[:3], 'to', mins[3:], 'main axes', H0[5], H0[6])
STAT = collections.Counter(); T = [0, 0]
def ents(): 
    for j in J:
        y = struct.unpack('>32I', j.b)[12:]
        for i in range(y[11], y[11] + y[12]): yield i
def world(v): return (v << 6) - 0x20000
def synth():                                                                  # a light grid of its own with every form of rows and runs
    a = SCR + 0x1000; ca, ra = random.choice([(0, 1), (1, 0)]); lo = [random.randrange(1000, 3000) for _ in range(3)]; nc = random.randrange(1, 14); tall = random.random() < .4; nzmax = random.randrange(256, 400) if tall else random.randrange(1, 40); hi = lo[:]; hi[ca] += nc - 1; hi[ra] += 11; hi[2] += nzmax
    ncol = random.choice([1, 2, 5, 300]); lights = [random.choice([0, 255, 1, 2, 7, 9]) for _ in range(random.choice([1, 2, 4]))]; rows = b''; starts = []; ents_ = []
    for c in range(nc):
        while len(rows) % 4: rows += bytes([random.randrange(256)])
        if random.random() < .1: starts.append(0xffff); continue
        starts.append(len(rows) // 4); n2 = random.randrange(1, 13); lo2 = lo[ra] + random.randrange(0, 3); nz = random.randrange(256, nzmax + 1) if tall and random.random() < .7 else random.randrange(1, min(nzmax, 255) + 1); z0 = lo[2] + random.randrange(0, 4); rows += struct.pack('>4HI', lo2, n2, z0, nz, len(ents_)); left = n2
        while left:
            k = random.randrange(1, left + 1); left -= k; h = 0 if random.random() < .2 else random.randrange(1, min(nz, 255) + 1); z = random.randrange(0, max(1, nz - h + 1))
            if not h: rows += bytes([k, 0]); continue
            rows += bytes([k, h, z & 255]) + (bytes([z >> 8]) if nz > 255 else b'')
            for _ in range(k * h): ents_.append(random.randrange(ncol) << 16 | random.choice(lights) << 8 | random.randrange(256))
    rows += bytes(random.randrange(256) for _ in range(16)); pos = a; H = list(H0); H[0] = random.choice([1, 2, 7, 0x101])
    H[1:4] = struct.unpack('>3I', struct.pack('>6H', *lo, *hi)); H[5], H[6] = ca, ra
    def put(d):
        nonlocal pos
        q = pos; m.write(q, d); pos = (pos + len(d) + 3 & ~3) + 4 * random.randrange(0, 33); return q
    H[7] = put(struct.pack('>%dH' % len(starts), *starts)); H[9] = put(rows); H[11] = put(struct.pack('>%dI' % len(ents_), *ents_) or bytes(4)); big = random.random() < .25
    if big: H[12] = ncol; H[13] = put(bytes(random.randrange(256) for _ in range(168 * ncol))); H[14] = 0
    else: H[14] = ncol; H[15] = put(bytes(random.randrange(256) for _ in range(54 * ncol)))
    nb = random.choice([0, 0, 1, 3]); bx = b''; ctr = [world(lo[k]) + 32 * (hi[k] - lo[k]) for k in range(3)]
    for _ in range(nb): r = random.choice([200, 2000, 20000]); bx += struct.pack('>6f', *[c - r * random.random() for c in ctr], *[c + r * random.random() for c in ctr]) + bytes(random.randrange(256) for _ in range(12)) + struct.pack('>HBB', random.randrange(ncol), random.randrange(256), random.randrange(256))
    H[16] = nb; H[17] = put(bx or bytes(40)); STAT['grid of its own, %s colours%s' % ('168 byte' if big else '54 byte', ', tall' if tall else '')] += 1; p32(HD, *H); return lo, hi
def volumes():
    a = SCR + 0x90000 // 1 if 0 else SCR + 0x80000; k = 0
    for i in random.sample(range(1, nprobe), min(nprobe - 1, random.choice([1, 3, 10]))):
        nv = random.choice([1, 2, 3]); d = b''
        for _ in range(nv):
            c = [random.choice(P0)[q] + random.gauss(0, 200) for q in range(3)]; r = random.choice([50, 300, 3000])
            for ax in range(3):
                for s in (1, -1): n = [0., 0., 0.]; n[ax] = float(s); n[(ax + 1) % 3] = random.choice([0., 0., .1]); d += struct.pack('>4f', *n, r - sum(n[q] * c[q] for q in range(3)))
        m.write(a, d); p32(probes + 80 * i + 64, a); p32(probes + 80 * i + 72, nv); a += len(d) + 16 * random.randrange(0, 9)
    STAT['probes with volumes'] += 1
P0 = []; V0 = {i: m.read(VIS + i, 1)[0] for i in ents()}
for i in ents(): P0.append(struct.unpack('>3f', m.read(ENTS + 92 * i + 60, 12)))
bad = runs = nb = 0; m.keep(); m.call(SPUOPT, 4)
for v in range(N):
    if v:
        lo, hi = mins[:3], mins[3:]; kind = random.choice(['near', 'near', 'map', 'grid', 'grid', 'grid', 'same'])
        if random.random() < .5: lo, hi = synth(); kind = 'grid' if kind in ('near', 'map') else kind
        if random.random() < .25 and nprobe > 1: volumes()
        poke(G + 476, bytes([random.choice([0, 1, 1])])); lig = random.random() < .3; STAT['extra lights'] += lig
        if random.random() < .1: p32(U(W + 380), 0x00000000 | U(U(W + 380)) & 0xffff); STAT['point in no cell'] += 1
        for i in ents():
            q = random.choice(P0)
            if kind == 'near': q = [c + random.gauss(0, 60) for c in q]
            if kind == 'map': q = [random.uniform(-9000, 9000) for _ in range(2)] + [random.uniform(-500, 1500)]
            if kind == 'grid': q = [random.uniform(world(lo[k]) - 100, world(hi[k]) + 200) for k in range(3)]
            if random.random() < .15: q = [float(round(c) & ~63) for c in q]                       # exactly on the grid
            if random.random() < .02: q = [c * 1000 for c in q]
            if random.random() < .9: pf(ENTS + 92 * i + 60, *q); 
            if lig and random.random() < .7: poke(ENTS + 92 * i + 87, bytes([random.choice([1, 255])]))
            if V0[i] == 1: poke(VIS + i, bytes([1 if random.random() < .8 else random.randrange(3)]))
        STAT['positions ' + kind] += 1
    JJ = J * random.choice([1, 2, 3])
    for k, j in enumerate(JJ):
        if k and random.random() < .5:                                        # the positions move between the jobs: new light again
            for i in ents():
                if random.random() < .5: q = struct.unpack('>3f', m.read(ENTS + 92 * i + 60, 12)); pf(ENTS + 92 * i + 60, *[c + random.gauss(0, 30) for c in q])
        warm = int(k > 0 or random.random() < .3)
        if not warm: m.call(SPUOPT, 7, 0xd100, 0x3f000)
        n, d, ok, q0, q1 = pair(j, warm, int(k > 0))
        if n is None: STAT['old program stops: ' + d[:70]] += 1; break
        runs += 1; nb += n; T[0] += q0[0]; T[1] += q1[0]; STAT['rows without loading'] += warm
        if d or not ok: bad += 1; print('VARIANT %d job %d (row %d): %d bytes different of %d' % (v, j.nr, k, len(d), n), ['%x %s' % (a, w) for a, w in d[:6]]); break
    undo()
    if bad > 5: break
print(sn, 'seed', seed, ': %d job runs, %d changed bytes, DIFFERENT %d, cycles old %.1f new %.1f ms' % (runs, nb, bad, T[0] / 3.2e6, T[1] / 3.2e6), 'lowest byte of the stack %x' % ROOM[0])
for k, n in sorted(STAT.items()): print('   %5d %s' % (n, k))
if len(sys.argv) > 5:                                                         # which instructions of the new code never ran
    m.call(SPUOPT, 4); P = {int(l.split()[0], 16) for l in open(D + 'sim/out/spuprof.txt')}; import subprocess; sym = sorted((int(l.split()[0], 16), l.split()[2]) for l in subprocess.run(['@SDK@/cell/host-win32/spu/bin/spu-lv2-nm.exe', sys.argv[5]], capture_output=True, text=True).stdout.splitlines() if len(l.split()) == 3)
    for lo, hi in ((0x4af0, 0x4fa0), (0x68f0, 0x7d68), (0x8168, 0x8e78)):
        r = []
        for a in range(lo, hi, 4):
            if a not in P and struct.unpack_from('>I', b, a - 0x4000)[0] not in (0x40200000, 0x00200000, 0):
                if r and r[-1][1] == a: r[-1][1] = a + 4
                else: r.append([a, a + 4])
        for x, y in r: print('   never ran %x..%x in %s' % (x, y, [n for q, n in sym if q <= x][-1]))
S.m.close()
