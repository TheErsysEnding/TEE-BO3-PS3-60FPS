"""t_gc.py snap n: the collection 281d50 in the finished build zm_t36s, with the old word at 281e08 and with gc_pf: random effects are over (low 14 bits of +180h = 0), random first / last place of the ring (also wrapped), lock taken, flag not set; gc_sort against 281d50 + 2816b0"""
import sys, os; A = sys.argv[1:]; sys.argv = ['x']; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path.insert(0, '@BO3@/build/wf1/r2_main'); import base, random, struct, collections
base.BLD = '@BO3@/build/wf1/attack_fig/bld/'; m = base.mk(A[0], 'main', elf='@BO3@/build/patch/zm_talls.elf'); m.option('cleanstack', 1); rnd = random.Random(5); M32 = 0xffffffff
fx = m.r32(0x16f961c); ring = m.r32(fx + 2504); eff = m.r32(fx + 2280); first, end = m.r32(ring + 24), m.r32(ring + 28); print(A[0], 'system %x ring %x first %d end %d used %d lock %x need %d trails %d' % (fx, ring, first, end, end - first, m.r32(ring + 0x830), m.r32(ring + 0x850), m.r32(ring + 20)))
NEW = m.r32(0x281e08); OLD = 0x33deffff; own = {0x281e08 + i for i in range(4)} | {0x28ee30 + i for i in range(4)}
def mem(): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if o[i] != b[i] and a + i not in own}
hs = [struct.unpack('>H', m.read(ring + 48 + 2 * (i & 1023), 2))[0] for i in range(first, end)]; bad = 0; n0 = n1 = 0; cnt = collections.Counter()
for it in range(int(A[1])):
    W = []; w = lambda a, b: (W.append((a, m.read(a, len(b)))), m.write(a, b))
    k = rnd.choice((0, 1, 4, 30, len(hs) // 2, len(hs)))
    for h in rnd.sample(hs, min(k, len(hs))): a = eff + 32 * h + 0x180; v = struct.unpack('>Q', m.read(a, 8))[0]; w(a, struct.pack('>Q', v & ~0x3fff))
    if rnd.random() < .5:                                                 # the ring somewhere else, also over the end of the field
        s = rnd.choice((rnd.randrange(1024), 1023, 1020, 0xfffffff0 if 0 else 5000)); w(ring + 24, struct.pack('>II', s, s + len(hs))); q = bytearray(m.read(ring + 48, 2048))
        for i, h in enumerate(hs): struct.pack_into('>H', q, 2 * ((s + i) & 1023), h)
        w(ring + 48, bytes(q))
    need = rnd.random() < .9; lk = rnd.choice((0, 0, 0, 0, 0, 0, 1, 3)); w(ring + 0x850, struct.pack('>I', need)); w(ring + 0x830, struct.pack('>I', lk)); out = []
    for v in (OLD, NEW): m.w32(0x281e08, v); r = m.call(0x281d50, fx, check=False); out.append((r.stop, mem(), tuple(r.abi), m.r32(ring + 24), m.r32(ring + 0x830))); m.reset(); n0 += r.n if v == OLD else 0; n1 += r.n if v == NEW else 0
    if out[0] != out[1] or out[0][0] != 'ret' or out[0][2]: bad += 1; print('DIFFERENT', it, out[0][0], out[1][0], len(out[0][1]), len(out[1][1]), out[0][2:], out[1][2:]) if bad < 5 else 0
    cnt[(need, lk > 0)] += 1
    if lk == 0:                                                          # gc_sort = collection, then sorting
        c = rnd.randrange(2); r = m.call(0x28ee24, fx, c, check=False); a = r.stop, mem(), tuple(r.abi); m.reset(); m.w32(0x28ee30, 0x4bff2881)
        def two(mm=0): pass
        r = m.call(0x281d50, fx, check=False); s1 = [(x, b) for x, o, b in m.changed()]; keep = [(x, m.read(x, len(b))) for x, b in s1]; m.reset()
        olds = [(x, m.read(x, len(b))) for x, b in keep]
        for x, b in keep: m.write(x, b)
        r = m.call(0x28ee24, fx, c, check=False); M2 = {x + i: b[i] for x, b in keep for i in range(len(b))}
        for x, o, b in m.changed(): M2.update({x + i: b[i] for i in range(len(b))})
        m.reset()
        for x, b in olds: m.write(x, b)
        m.w32(0x28ee30, 0x48000001 | ((0xd31680 - 0x28ee30)) & 0x3fffffc); d = [x for x in a[1] if M2.get(x, None) != a[1][x] and not 0xd0000000 <= x < 0xd0200000 and x not in own]; d += [x for x in M2 if x not in a[1] and M2[x] != m.read(x, 1)[0] and not 0xd0000000 <= x < 0xd0200000 and x not in own]
        if a[0] != 'ret' or d or a[2]: bad += 1; print('SORT DIFFERENT', it, a[0], len(d), ['%x' % x for x in d[:6]], a[2]) if bad < 8 else 0
    for x, b in reversed(W): m.write(x, b)
print('%s: %d cases %s, %d different; instructions per call %d -> %d' % (A[0], int(A[1]), dict(cnt), bad, n0 // int(A[1]), n1 // int(A[1]))); m.close()
