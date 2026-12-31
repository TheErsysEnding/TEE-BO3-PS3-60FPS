"""mvrand.py snap number seed [part] [MX]: random moved bodies of the client (single calls of 193050 = map + entities, movement of the player), old program against the part. Begin, end, size, mask are taken from the real calls of the picture and changed; many go towards entities"""
import sys, random, math, time, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
ODD = int(os.environ.get('ODD', '0')); snap, N, seed = A[0], int(A[1]), int(A[2]); part = A[3] if len(A) > 3 else 'walk'; rnd = random.Random(seed); FN = 0x193050; CALLS = []; ST = []
if len(A) > 4: os.environ['WALKDEF'] = 'MX=' + A[4]
m = rig(snap, 'main'); m.option('cleanstack', 1)
def cap(mm):
    r = [x & 0xffffffff for x in mm.regs.r[3:11]]; CALLS.append((r, [mm.rf(a, 3) if 0x10000 < a < 0xe0000000 else None for a in r], mm.regs.copy())); return 'original'
m.hook(FN, py=cap); run(m, 'main'); m.unhook(FN); m.reset()
if __name__ == '__main__' and N == 0:
    for r, f, R in CALLS: print(['%x' % x for x in r], [[round(v, 2) for v in q] if q else None for q in f])
    m.close(); sys.exit()
m.reset(); W, S, K = load_parts(m, part.split(','), on=False); B = 0x2c9f000; RES, SA, EA, MI, MA, X10 = (B + 128 * i for i in range(6))
cg = m.r32(0xf373f4); ENT = m.r32(0xf373fc); P = []                                   # places: begin and end of the real calls, places of entities with a box
for r, f, R in CALLS: P += [f[1], f[4]]
BOX = []
for i in range(1022):
    b = m.rf(ENT + 1592 * i + 64, 8)
    if any(b[:3]) and all(abs(x) < 1e5 for x in b[:6]): BOX.append((i, b[:3], b[4:7]))
sizes = [(f[2], f[3]) for r, f, R in CALLS] + [((0.0,) * 3,) * 2]; masks = sorted({r[6] for r, f, R in CALLS}) + [0x2000000, 0x2818011, 0x1000000, 0xffffffff, 1, 0x806c31]
ents = [r[5] for r, f, R in CALLS]; print(snap, len(CALLS), 'real calls,', len(BOX), 'entities with a box; masks', ['%x' % x for x in masks], 'left out', ents)
def body():
    p = rnd.choice(P); k = rnd.random()
    if k < 0.45: i, lo, hi = rnd.choice(BOX); q = [rnd.uniform(lo[j] - 30, hi[j] + 30) for j in range(3)]; s = [x + rnd.uniform(-120, 120) for x in q]; e = [q[j] + (q[j] - s[j]) * rnd.uniform(0, 1.5) for j in range(3)]
    elif k < 0.85:
        s = [x + rnd.uniform(-50, 50) for x in p]; a = rnd.uniform(0, 2 * math.pi); l = rnd.choice((0, rnd.uniform(0, 5), rnd.uniform(5, 80), rnd.uniform(80, 600))); e = [s[0] + l * math.cos(a), s[1] + l * math.sin(a), s[2] + rnd.choice((0, rnd.gauss(0, 20)))]
    else: s = [x + rnd.uniform(-900, 900) for x in p]; e = [x + rnd.uniform(-400, 400) for x in s]
    z = rnd.choice(sizes) if rnd.random() < 0.6 else (tuple(-rnd.uniform(0, 40) for _ in range(3)), tuple(rnd.uniform(0, 70) for _ in range(3)))
    pe = rnd.choice((0, 0, 0, rnd.choice(BOX)[0], 1022, 1))
    if ODD and rnd.random() < 0.5:                                                    # numbers no game makes: NaN, infinite, huge, tiny
        z = (tuple(z[0]), tuple(z[1])); t = rnd.choice((s, e)); t[rnd.randrange(3)] = rnd.choice((float('nan'), float('inf'), float('-inf'), 1e30, -1e30, 1e-42, 3e9))
    return s, e, z, pe, rnd.choice(masks)
def one(v, on):
    for a, o, w in W: m.w32(a, w if on else o)
    s, e, z, pe, mk_ = v; m.wf(SA, *s); m.wf(EA, *e); m.wf(MI, *z[0]); m.wf(MA, *z[1]); m.write(X10, bytes(64)); m.write(RES, bytes(range(96)))
    return m.call(FN, RES, SA, MI, MA, EA, pe, mk_, X10, limit=20 * 10 ** 6, check=False)
def out(x):
    M = {a + i: b[i] for a, o, b in m.changed() for i in range(len(b))}
    for a, o, w in W:
        for i in range(4): M.pop(a + i, None)
    return x.stop, m.read(RES, 96), M, tuple(x.abi or ())
if __name__ == '__main__':
    bad = hit = ent = n0 = n1 = 0; t0 = time.time(); left = collections.Counter(); m.costs('game')
    for i in range(N):
        v = body(); x = one(v, 0); a = out(x); n0 += x.n; m.reset(); x = one(v, 1); b_ = out(x); n1 += x.n; m.reset(); f = struct.unpack_from('>f', a[1], 16)[0]; hit += f < 1; e_ = struct.unpack_from('>H', a[1], 40)[0]; ent += f < 1 and e_ not in (1022, 1023)
        if a != b_:
            bad += 1
            if bad < 6: print('DIFFERENT', i, v, a[0], b_[0], m.where(x)[:80], '\n  ', a[1].hex(' ', 4), '\n  ', b_[1].hex(' ', 4), a[3], b_[3], sorted('%x' % q for q in set(a[2]) | set(b_[2]) if a[2].get(q) != b_[2].get(q))[:8])
        if time.time() - t0 > 80: N = i + 1; break
    print('%s: %d bodies, %d hit something, %d of them an entity, %d DIFFERENT; instructions %.0f -> %.0f; %.0f s' % (snap, N, hit, ent, bad, n0 / N, n1 / N, time.time() - t0)); m.close()
