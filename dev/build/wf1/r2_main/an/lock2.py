"""can a function that takes lock 40 or 45 reach one that takes lock 4? (over all their code, more than the held part)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('@BO3@/build/wf1/r2_main/an/lock.py')
LK = collections.defaultdict(set); E2 = g
W0, base0, br0, t0, a0, lastli = g['W'], g['base'], g['br'], g['t'], g['a'], g['lastli']
for x in a0[br0 & (t0 == 0x5ad828) & ((W0 & 1) == 1)].tolist(): LK[lastli(x, 4)].add(fs(x))
STOP2 = STOP + (0x5b9398, 0x5b923c, 0x246808, 0x58ed88, 0x5afbac, 0x5b4ac0, 0x5e7450, 0x95762c, 0x957210, 0x58f580, 0x58f774, 0x5af550, 0x5af154, 0x5af328, 0x1eccac)
F4 = LK[4]; print('lock 4:', ' '.join('%x' % f for f in sorted(F4)))
for k in (40, 45):
    r = []
    for f in sorted(LK[k]):
        P = reach(f, STOP2); h = [x for x in P if x in F4 and x != f]
        if h: r.append(path(P, h[0])[:160])
    print('lock', k, len(LK[k]), 'functions, reaching lock 4:', len(r), ' | '.join(r[:8]))
# which locks can the step take?
for f in (0xe5d20, 0x637fd0, 0x636a18, 0x637c38, 0x636d38, 0x636900, 0x633c38, 0x633cb0):
    P = reach(f, STOP2 + (0x9c0c4, 0x98e90)); print('%x reaches %d functions, locks' % (f, len(P)), {k: ['%x' % x for x in v if x in P] for k, v in LK.items() if any(x in P for x in v)})
