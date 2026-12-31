"""t_stop.py snap n seed NK NL NP [defect=k]: one thread is stopped in front of a random instruction of the new code (or of a function it calls), then the other thread runs 1 to 3 whole rays with the same new code and tables, then the first goes on.
All answers must be those of the old program. Tables of the given size, always built anew (WAITB = WAITF = 0)"""
import sys; A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=') for x in sys.argv[1:] if '=' in x); sys.argv = ['x']
from base import *
import collections, shutil
snap, N, seed, NK, NL, NP = A[0], *map(int, A[1:6]); rnd = random.Random(seed); DF = int(O.get('defect', 0))
# own copy of the sources with other table sizes / a deliberate mistake
D0 = ME + 'v%d_%d_%d_%d/' % (NK, NL, NP, DF); os.makedirs(D0 + 'fig', exist_ok=True)
for f in ('fig.S', 'balls.S', 'balls.py'): shutil.copy(ME + 'fig/' + f, D0 + 'fig/' + f)
c = open(ME + 'fig/fig.c', encoding='utf8').read()
def rep(a, b):
    global c
    assert c.count(a) == 1, (a, c.count(a)); c = c.replace(a, b)
rep('#define NK 40u', '#define NK %du' % NK); rep('#define NL 16u', '#define NL %du' % NL); rep('#define NP 48u', '#define NP %du' % NP)
if DF == 1: rep('if (UNL(VOL(w->gen) != gen)) {', 'if (0) {')
if DF == 2: rep('sync_(); if (UNL(VOL(k->ver) != v)) return 1;', 'sync_();')
if DF == 3: rep('if (UNL(v & 1 || !same(k, o, hits))) {', 'if (UNL(!same(k, o, hits))) {')
open(D0 + 'fig/fig.c', 'w', encoding='utf8', newline='\n').write(c); mk.D = D0
m, RM, RS = both(snap); W, S, n = part(m, cdefs=('-DWAITB=0u', '-DWAITF=0u')); m.keep(); SD = {}
for side, R in (('client', RM), ('server', RS)):
    r = R.r; T = targets(m, side); SD[side] = (R, r[3] & M32, r[4] & M32, r[5] & M32, r[6] & M32, T, [t for t in T if t[2] in ((18,) if side == 'client' else (2,))])
def setup(side, s, e, mk_):
    R, res, sa, ea, fa, T, mv = SD[side]; m.wf(sa, *s); m.wf(ea, *e); q = R.copy()
    if side == 'client': q.r[7] = mk_
    else: m.w32(fa, mk_)
    return q
def ans(side, x): return x.stop, x.r3 & M32, m.read(SD[side][1], 64), tuple(x.abi) if x.ok else ()
def ans_(side, x): return x.stop, x.r3 & M32, m.read(SD[side][1], 64)
LIM = 8 * 10 ** 6; f0 = S['fg_test']; hi = max(S.values()) ; END = AT + n
FN = sorted(v for k, v in S.items() if k in ('fg_test', 'balls', 'hit_m', 'build', 'keep', 'more', 'find', 'same_', 'h_fsv', 'h_fcl')); RG = {v: (FN + [END])[FN.index(v) + 1] for v in FN}; nm = {v: k for k, v in S.items() if v in FN}
code = m.r32(AT, n // 4); PC = {nm[v]: [a for a in range(v, RG[v], 4) if code[(a - AT) // 4] not in (0, 0x60000000)] for v in FN}
print({k: len(v) for k, v in PC.items()}, flush=True)
words(m, W, 1)
for i in range(60):
    for side in SD: x = m.go(setup(side, *ray(rnd, SD[side][6])), LIM, False); assert x.stop == 'ret', m.where(x)
wk = m.read(WLO, WHI - WLO); m.reset(); m.write(WLO, wk); m.keep(); bad = collections.Counter(); at_ = collections.Counter(); t0 = time.time(); reached = 0; low = 0
OT = {'client': 'server', 'server': 'client'}
SUB = {}
for i in range(N):
    if i % 40 == 0: SUB = {k: rnd.sample(SD[k][6], min(5, len(SD[k][6]))) for k in SD}
    A_ = rnd.choice(('client', 'server')); B_ = OT[A_]; ra = ray(rnd, SUB[A_] if rnd.random() < .93 else SD[A_][5]); rb = [ray(rnd, SUB[B_] if rnd.random() < .8 else SD[B_][5]) for _ in range(rnd.choice((1, 1, 2, 3)))]
    # old answers
    words(m, W, 0); a0 = ans_(A_, m.go(setup(A_, *ra), LIM, False)); m.reset(); b0 = []
    for r in rb: words(m, W, 0); b0.append(ans_(B_, m.go(setup(B_, *r), LIM, False)))
    m.reset()
    f = rnd.choices(('fg_test', 'balls', 'hit_m', 'build', 'keep', 'more', 'find', 'same_', 'orig'), (12, 5, 6, 3, 4, 2, 1, 1, 4))[0]; pc = rnd.choice((0x630ba8, 0x63028c, 0x640050, 0x38bec4, 0x116a20, 0x68c7cc)) if f == 'orig' else rnd.choice(PC[f]); nth = rnd.choice((1, 1, 1, 2, 3, 5, 12))
    m.write(WLO, wk); words(m, W, 1); q = setup(A_, *ra); m.hook(pc, stop=True); x = m.go(q, LIM, False); c_ = 1
    while x.stop in ('hook', 'addr') and x.regs.pc == pc and c_ < nth: x = m.go(x.regs.copy(), LIM, False, over=1); c_ += 1
    m.unhook(pc); st = x.stop in ('hook', 'addr') and x.regs.pc == pc
    if st:
        reached += 1; at_[f] += 1; K = x.regs.copy(); b1 = []
        for r in rb: y = m.go(setup(B_, *r), LIM, False); b1.append(ans_(B_, y))
        x = m.go(K, LIM, False); a1 = ans_(A_, x)
    else: a1 = ans_(A_, x); b1 = b0
    wk = m.read(WLO, WHI - WLO); low += struct.unpack_from('>f', a0[2], 16)[0] < 1
    if a1 != a0 or b1 != b0:
        bad[f] += 1
        if sum(bad.values()) < 8: print('DIFFERENT', i, A_, 'stopped at %s+%x (%x) nth %d' % (f, pc - (S[f] if f in S else 0), pc, nth), a1[:2], a0[:2], [y[0] for y in b1], 'A' if a1 != a0 else '', 'B' if b1 != b0 else '', m.where(x)[:200] if x.stop != 'ret' else '')
    if m.r32(WORK): print('LOCK stays taken', i, f, '%x' % pc); m.w32(WORK, 0); wk = m.read(WLO, WHI - WLO)
    m.reset()
m.write(WLO, wk); c = struct.unpack('>24I', m.read(WORK + 32, 96)); ml = m.r32(WORK, 7)
print('%s tables %d/%d/%d defect %d: %d cases, %d stopped in the middle %s, %d answers below 1, WRONG %s; counters %s; gen %d lists %d groups %d; %.0f s' % (snap, NK, NL, NP, DF, N, reached, dict(at_), low, dict(bad), c[:12], *ml[1:4], time.time() - t0)); m.close()
