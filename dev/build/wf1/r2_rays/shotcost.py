"""shotcost.py snap parts|- number [-t] [-n N]: client rays like those of the own shots: eye, view direction +- 4 degrees, 8192 long, then from the hit point on and back again (penetration), mask 280e813. Caches stay warm from ray to ray but between two
rays 256 KB of other memory go through the L2 cache (-c). Costs by function"""
import sys, random, math; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own, tree
snap, parts, N = A[0], A[1], int(A[2]); rnd = random.Random(3); m = rig(snap, 'main'); m.option('cleanstack', 1); m.keep(); S = {}; K = []
if parts != '-': W, S, K = load_parts(m, parts.split(','))
own(m); m.symbols(S, True); m._st = None; FN = 0x1932c0
m.hook(FN, stop=True); r = m.call(0xd5d68, 0, check=False); m.unhook(FN); m.keep(); m.ext(); R = r.regs.copy(); R.lr = 0xfffffff0
q = [R.r[i] & 0xffffffff for i in range(3, 6)]; s0, e0 = m.rf(q[1], 3), m.rf(q[2], 3); L = math.dist(s0, e0); d0 = [(b - a) / L for a, b in zip(s0, e0)]; print(snap, 'eye', [round(x) for x in s0], 'direction', [round(x, 3) for x in d0])
def one(s, e, mk=0x280e813): m.wf(q[1], *s); m.wf(q[2], *e); r = R.copy(); r.r[7] = mk; x = m.go(r, 3 * 10 ** 6, False); assert x.stop == 'ret', m.where(x); return x
def shot():
    a = [rnd.gauss(0, 0.035) for _ in range(3)]; d = [d0[i] + a[i] for i in range(3)]; l = math.sqrt(sum(x * x for x in d)); d = [x / l for x in d]; e = [s0[i] + d[i] * 8192 for i in range(3)]; V = [(list(s0), e)]
    x = one(*V[0]); fr = m.rf(q[0] + 16); m.reset(); h = [s0[i] + (e[i] - s0[i]) * fr for i in range(3)]; g = [h[i] + d[i] * 1 for i in range(3)]; t = [g[i] + d[i] * 300 for i in range(3)]; V += [(g, t), (t, g)]; return V
RAYS = [v for _ in range(N) for v in shot()]
for v in RAYS: one(*v)
wk = m.read(WLO, WHI - WLO); m.reset(); m.write(WLO, wk); m.keep(); m.costs('game'); m.option('mode', 2); m.option('coldcache')
hits = 0; cy = [0, 0, 0]; n = 0
for i, v in enumerate(RAYS):
    x = one(*v); cy[i % 3] += x.cyc; n += x.n; hits += struct.unpack('>H', m.read(q[0] + 40, 2))[0] < 1022
p = m.profile(); m.option('mode', 0)
print('%s: %d shots = %d rays, %d hit an entity; per shot %.3f ms (first %.3f, on %.3f, back %.3f), %d instructions' % (parts, N, len(RAYS), hits, sum(cy) / N / 3192e3, *[c / N / 3192e3 for c in cy], n / N))
if '-m' in A:                                              # the parts of the map: how often, what the time is spent with
    T = p.addr; q3 = len(RAYS); c = lambda a: T.get(a, (0, 0, 0, 0))[0] / q3
    print('per ray: tree nodes %.1f (axis %.1f, other %.1f), splits %.1f, leaves %.1f, leaf boxes %.1f, 599f18 calls %.1f nodes %.1f, brush refs %.1f, 5999c8 %.1f behind the box %.1f extra planes %.1f, 595974 %.1f' % tuple(c(x) for x in (0x59a9f8, 0x59aa08, 0x59aa34, 0x59ab24, 0x59a510, 0x59a328, 0x599f18, 0x599fe4, 0x59a030, 0x5999c8, 0x599b20, 0x599cf4, 0x595974)))
    for f in (0x59b560, 0x59a8a8, 0x59a510, 0x59a328, 0x599f18, 0x5999c8, 0x595974, 0x595574, 0x5a1e04, 0x192278, 0x191a78):
        w = p.causes(f); t = sum(w.values()); print('%x %8.0f cycles per ray: %s' % (f, t / q3, ' '.join('%s %.0f' % (k, x / q3) for k, x in list(w.items())[:9])))
if '-a' in A:                                              # instructions of some functions with the most time: python shotcost.py fire fig 25 -a 59a8a8,599f18
    import bisect
    for f in A[A.index('-a') + 1].split(','):
        f = int(f, 16); F = m.fstarts(); e = int(F[F.searchsorted(f, 'right')]); X = [x for x in p.A if f <= x['a'] < e]; X.sort(key=lambda x: -float(x['c'])); print(m.name(f))
        for x in X[:16]: w = dict(sorted(zip(p.WHY, x['w']), key=lambda y: -y[1])[:3]); print('   %x %6.1f times per ray, %7.0f cycles per ray (%s)  L1 %.1f L2 %.1f' % (x['a'], x['n'] / len(RAYS), x['c'] / len(RAYS), ' '.join('%s %.0f' % (k, v / len(RAYS)) for k, v in w.items()), x['m'][1] / len(RAYS), x['m'][2] / len(RAYS)))
p.show(int(A[A.index('-n') + 1]) if '-n' in A else 25, 'fn')
if '-t' in A: tree(m, p, FN, 0.02 * N, 9)
m.close()
