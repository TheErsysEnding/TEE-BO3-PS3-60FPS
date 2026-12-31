"""mrand.py snap number seed [NST]: random ways through the map (single calls of 59b560 = trace of a ray or a body through the world), old program (zm_t35s) against the part map.
Begin, length, size of the body, contents and context are taken from the real calls of the picture and of the server frame and changed at random. Compared: the whole answer (64 bytes) and all changed memory."""
import sys, random, math, time, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
snap, N, seed = A[0], int(A[1]), int(A[2]); NST = int(A[3]) if len(A) > 3 else None; rnd = random.Random(seed); FN = 0x59b560; CALLS = []
def cap(mm):
    r = [x & 0xffffffff for x in mm.regs.r[3:11]]; g = lambda a, n: tuple(mm.rf(a, n)); CALLS.append((g(r[1], 3), g(r[2], 3), g(r[3], 3), g(r[4], 3), r[5], mm.read(r[6], 40), r[6])); return 'original'
for w in ('main', 'server'):
    m = rig(snap, w); m.option('cleanstack', 1); m.hook(FN, py=cap); run(m, w); m.unhook(FN)
    if w == 'main': m.close()
print(snap, len(CALLS), 'real calls; sizes', collections.Counter((c[2], c[3]) for c in CALLS).most_common(5)); print('  contents', [('%x' % k, n) for k, n in collections.Counter(c[4] for c in CALLS).most_common(12)]); print('  contexts', collections.Counter(c[5].hex(' ', 4) for c in CALLS).most_common(4))
m.reset(); m.keep(); defs = dict(NST=NST) if NST else {}
b, y = mk.build('map', AT, (), regen=False, **defs); m.write(AT, b); W = [(a, mk.old(a), w) for a, w in mk.places('map', y)]; m.keep()
B = 0x2c9c000; RES, SA, EA, MI, MA, CX = (B + 128 * i for i in range(6)); sizes = sorted({(c[2], c[3]) for c in CALLS}); masks = sorted({c[4] for c in CALLS}) + [0xffffffff, 1, 0x2000]
P0 = [c[0] for c in CALLS] + [c[1] for c in CALLS]; ctxs = sorted({c[5] for c in CALLS if struct.unpack_from('>I', c[5], 8)[0] == 0}); print(len(sizes), 'sizes,', len(masks), 'masks,', len(ctxs), 'contexts without a list')
def ray():
    p = rnd.choice(P0); k = rnd.random(); s = [x + rnd.uniform(-60, 60) for x in p] if k < 0.8 else [x + rnd.uniform(-900, 900) for x in p]; a, z = rnd.uniform(0, 2 * math.pi), rnd.gauss(0, 0.4); d = [math.cos(a) * math.cos(z), math.sin(a) * math.cos(z), math.sin(z)]
    k = rnd.random(); l = 8192 if k < 0.35 else rnd.uniform(200, 3000) if k < 0.7 else rnd.uniform(0, 200) if k < 0.9 else 10 ** rnd.uniform(-5, 1)
    if rnd.random() < 0.12: q = rnd.randrange(3); d = [0.0 if i != q else rnd.choice((1.0, -1.0)) for i in range(3)]
    if rnd.random() < 0.08: s = [float(round(x)) for x in s]
    z = rnd.choice(sizes) if rnd.random() < 0.5 else ((0.0,) * 3,) * 2 if rnd.random() < 0.7 else (tuple(-rnd.uniform(0, 40) for _ in range(3)), tuple(rnd.uniform(0, 70) for _ in range(3)))
    return s, [s[i] + d[i] * l for i in range(3)], z, rnd.choice(masks), rnd.choice(ctxs)
def one(v, on):
    for a, o, w in W: m.w32(a, w if on else o)
    s, e, z, mk_, cx = v; m.wf(SA, *s); m.wf(EA, *e); m.wf(MI, *z[0]); m.wf(MA, *z[1]); m.write(CX, cx + bytes(24)); m.write(RES, bytes(range(64)))
    return m.call(FN, RES, SA, EA, MI, MA, mk_, CX, limit=20 * 10 ** 6, check=False)
def out(x):
    M = {a + i: b[i] for a, o, b in m.changed() for i in range(len(b))}
    for a, o, w in W:
        for i in range(4): M.pop(a + i, None)
    return x.stop, m.read(RES, 64), M, tuple(x.abi or ())
bad = hit = n0 = n1 = start = tris = 0; t0 = time.time(); fr = collections.Counter(); C = collections.Counter(); big = 0
if __name__ == '__main__':
    for i in range(N):
        v = ray(); x = one(v, 0); a = out(x); n0 += x.n; big = max(big, x.n); m.reset(); x = one(v, 1); b_ = out(x); n1 += x.n; m.reset(); f = struct.unpack_from('>f', a[1], 16)[0]; hit += f < 1; start += f == 0; tris += struct.unpack_from('>i', a[1], 60)[0] != 0
        if a != b_:
            bad += 1
            if bad < 6: print('DIFFERENT', i, v[0], v[1], v[2], '%x' % v[3], a[0], b_[0], m.where(x)[:80], '\n  ', a[1].hex(' ', 4), '\n  ', b_[1].hex(' ', 4), a[3], b_[3], sorted('%x' % q for q in set(a[2]) | set(b_[2]) if a[2].get(q) != b_[2].get(q))[:8])
        if time.time() - t0 > 92: N = i + 1; break
    print('%s: %d ways, %d hit something, %d begin inside, %d DIFFERENT; instructions %.0f -> %.0f (longest %d); %.0f s' % (snap, N, hit, start, bad, n0 / N, n1 / N, big, time.time() - t0)); m.close()
