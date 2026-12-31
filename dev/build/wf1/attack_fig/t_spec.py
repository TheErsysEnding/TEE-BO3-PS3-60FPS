"""t_spec.py = t_all.py with special numbers in the rays: t_all.py snap n seed [mut]: random rays at EVERY entity with an object (not only zombies), all masks also 0 and ffffffff, client and server, old program against part fig: answer, memory, registers that must be kept (ABI)"""
import sys; A = sys.argv[1:]; sys.argv = ['x']
from base import *
import collections
snap, N, seed = A[0], int(A[1]), int(A[2]); rnd = random.Random(seed)
SP = [0.0, -0.0, float('nan'), float('inf'), float('-inf'), 1e30, -1e30, 3e38, 1e-40, -1e-40, 131072.0, -131072.0]
_ray = ray
def ray(rnd, T, wide=1.0):
    s, e, k = _ray(rnd, T, wide); z = rnd.random(); s = list(s); e = list(e)
    if z < .2: e = list(s)
    elif z < .3: e = [s[i] + rnd.choice((0, 1e-6, -1e-6, 1e-3)) for i in range(3)]
    elif z < .75:
        for _ in range(rnd.choice((1, 1, 2, 3))): (s if rnd.random() < .5 else e)[rnd.randrange(3)] = rnd.choice(SP)
    elif z < .85: i = rnd.randrange(3); e[i] = s[i]
    return s, e, k
m, RM, RS = both(snap); W, S, n = part(m, cdefs=('-DWAITB=0u', '-DWAITF=0u')); m.option('cleanstack', 1); m.keep()
Z = []
for side, R in (('client', RM), ('server', RS)):
    r = R.r; res, sa, ea = r[3] & M32, r[4] & M32, r[5] & M32; fa = r[6] & M32; T = targets(m, side); mv = [t for t in T if t[2] in ((18,) if side == 'client' else (2,))]
    def one(s, e, mk_, on):
        words(m, W, on); m.wf(sa, *s); m.wf(ea, *e); q = R.copy()
        if side == 'client': q.r[7] = mk_
        else: m.w32(fa, mk_)
        return m.go(q, 5 * 10 ** 6, False)
    OWNW = {a + i for a, o, w in W for i in range(4)}
    def out(x): return x.stop, x.r3 & M32, m.read(res, 64), {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not WLO <= a + i < WHI and a + i not in OWNW}, x.abi
    for on in (0, 1):
        for i in range(150): x = one(*ray(rnd, mv if i % 2 else T), on); assert x.stop == 'ret', m.where(x)
        wk = m.read(WLO, WHI - WLO); m.reset(); m.write(WLO, wk); m.keep()
    bad = lim = hit = stk = 0; kinds = collections.Counter(); no = nn = 0; tab = collections.Counter(); t0 = time.time()
    for i in range(N):
        s, e, mk_ = ray(rnd, T if rnd.random() < 0.6 else mv, 1.3); m.write(WLO, wk)
        x = one(s, e, mk_, 0); a = out(x); no += x.n; m.reset(); m.write(WLO, wk); x = one(s, e, mk_, 1); b = out(x); nn += x.n; wk = m.read(WLO, WHI - WLO); m.reset(); m.write(WLO, wk); m.keep()
        en = struct.unpack_from('>H', a[2], 40)[0]; f = struct.unpack_from('>f', a[2], 16)[0]; hit += f < 1.0 and en != 1022; kinds[next((t[2] for t in T if t[0] == en), 'world')] += 1; lim += a[0] != 'ret'
        if a != b and a[:3] == b[:3] and a[4] == b[4]:
            dw = {q & ~3 for q in set(a[3]) | set(b[3]) if a[3].get(q) != b[3].get(q)}; rd = lambda M, q: int.from_bytes(bytes(M.get(q + i, m.read(q + i, 1)[0]) for i in range(4)), 'big')
            if all(rd(a[3], q) >> 21 == rd(b[3], q) >> 21 == 0xd0000000 >> 21 for q in dw): b = a; stk += 1
        if a != b:
            bad += 1
            if bad < 6: d = sorted(q for q in set(a[3]) | set(b[3]) if a[3].get(q) != b[3].get(q)); print('DIFFERENT', side, i, s, e, '%x' % mk_, a[:2], b[:2], 'answer same' if a[2] == b[2] else (a[2].hex(' ', 4), b[2].hex(' ', 4)), ['%x' % q for q in d[:8]], a[4], b[4])
    c = struct.unpack('>24I', m.read(WORK + 32, 96)); ml = m.r32(WORK, 7)
    print('%s %s: %d rays at %d entities, %d hit an entity, %d DIFFERENT, %d did not end, %d only stack addresses; hit kinds %s; instructions %d -> %d; counters %s; lock %d gen %d lists %d groups %d; %.0f s' % (snap, side, N, len(T), hit, bad, lim, stk, dict(kinds), no / N, nn / N, c[:12], *ml[:4], time.time() - t0), flush=True)
m.close()
