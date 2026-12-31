"""t_two.py snap n seed [small] [defect]: main thread (client ray) and server thread (server ray) really mixed instruction by instruction in random slices, tables small and always built anew (WAITB = WAITF = 0, few kinds / lists / groups):
each answer must be the one of the old program alone. Control = old program mixed in the same way"""
import sys; A = sys.argv[1:]; sys.argv = ['x']
from base import *
import collections
snap, N, seed = A[0], int(A[1]), int(A[2]); rnd = random.Random(seed); small = 'small' in A
if small or 'defect' in A:
    c = open(ME + 'fig/fig.c', encoding='utf8').read(); c0 = c
    if small:
        for a, b in (('#define NK 40u', '#define NK 3u'), ('#define NL 16u', '#define NL 2u'), ('#define NP 48u', '#define NP 8u')): assert a in c; c = c.replace(a, b)
        c = c.replace('u8 pad[128 - 2 * NK]', 'u8 pad[128 - 2 * NK]')
    if 'defect' in A:                                                            # deliberate mistake: the last look at the generation is missing
        a = 'if (UNL(VOL(w->gen) != gen)) {'; assert a in c; c = c.replace(a, 'if (0) {')
    open(ME + 'fig/fig.c', 'w', encoding='utf8', newline='\n').write(c)
try:
    m, RM, RS = both(snap); W, S, n = part(m, cdefs=('-DWAITB=0u', '-DWAITF=0u'))
finally:
    if small or 'defect' in A: open(ME + 'fig/fig.c', 'w', encoding='utf8', newline='\n').write(c0)
m.keep(); SD = {}
for side, R in (('client', RM), ('server', RS)):
    r = R.r; T = targets(m, side); SD[side] = (R, r[3] & M32, r[4] & M32, r[5] & M32, r[6] & M32, T, [t for t in T if t[2] in ((18,) if side == 'client' else (2,))])
def setup(side, s, e, mk_):
    R, res, sa, ea, fa, T, mv = SD[side]; m.wf(sa, *s); m.wf(ea, *e); q = R.copy()
    if side == 'client': q.r[7] = mk_
    else: m.w32(fa, mk_)
    return q
def alone(side, q): x = m.go(q, 8 * 10 ** 6, False); return x.stop, x.r3 & M32, m.read(SD[side][1], 64), x.abi
def mixed(qa, qb, sl):
    """both threads step by step"""
    R = {'client': qa, 'server': qb}; done = {}; n = 0; last = None; sw = 0
    while len(done) < 2 and n < 60000:
        t = rnd.choice([k for k in R if k not in done]); k = rnd.choice(sl); sw += t != last; last = t; n += 1
        x = m.go(R[t].copy(), k, False, False); R[t] = x.regs
        if x.stop == 'limit': continue
        done[t] = x.stop, x.r3 & M32, m.read(SD[t][1], 64)
    return done, sw
OWNW = {a + i for a, o, w in W for i in range(4)}
def mem(): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not WLO <= a + i < WHI and a + i not in OWNW}
words(m, W, 1)
for i in range(60):
    for side in SD: x = alone(side, setup(side, *ray(rnd, SD[side][6]))); assert x[0] == 'ret', x
wk = m.read(WLO, WHI - WLO); m.reset(); m.write(WLO, wk); m.keep(); bad = collections.Counter(); hits = 0; t0 = time.time(); sws = 0; memd = 0
for i in range(N):
    ra = ray(rnd, SD['client'][6]); rb = ray(rnd, SD['server'][6]); words(m, W, 0); m.write(WLO, wk); qa = setup('client', *ra); qb = setup('server', *rb); m.keep()
    a = alone('client', qa.copy()); b = alone('server', qb.copy()); M0 = mem(); m.reset(); ctl = i % 5 == 0
    if ctl:
        d, s = mixed(qa, qb, (200, 1000, 5000)); bad['control'] += not (d.get('client') == a[:3] and d.get('server') == b[:3]); m.reset()
    words(m, W, 1); m.keep(); sl = rnd.choice(((1, 5, 20, 100), (10, 50, 300), (100, 1000, 4000), (1, 3, 9000))); d, s = mixed(qa, qb, sl); sws += s; M1 = mem(); wk = m.read(WLO, WHI - WLO); m.reset()
    for t, o in (('client', a), ('server', b)):
        f = struct.unpack_from('>f', o[2], 16)[0]; hits += f < 1.0
        if d.get(t) != o[:3]:
            bad[t] += 1
            if sum(bad.values()) < 8: print('DIFFERENT', i, t, sl, d.get(t, ('no end',))[:2], o[:2], (d[t][2].hex(' ', 4), o[2].hex(' ', 4)) if t in d else '')
    q = [x for x in set(M0) | set(M1) if M0.get(x) != M1.get(x)]; memd += bool(q)
    if q and memd < 4: print('   memory', i, len(q), ['%x' % x for x in sorted(q)[:6]])
m.write(WLO, wk); c = struct.unpack('>24I', m.read(WORK + 32, 96)); ml = m.r32(WORK, 7)
print('%s %s: %d pairs, %d answers below 1, %d switches on average, WRONG %s, pairs with other memory %d; counters %s; lock %d gen %d lists %d groups %d; %.0f s' % (snap, 'small tables' if small else 'full tables', N, hits, sws / N, dict(bad), memd, c[:12], *ml[:4], time.time() - t0)); m.close()
