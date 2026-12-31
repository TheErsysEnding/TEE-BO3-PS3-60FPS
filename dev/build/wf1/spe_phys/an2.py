"""branches: how many taken branches are left when every conditional branch falls through on its likely side"""
import sys; from lst import image; from spuisa import *
for k in ('phys', 'coll'):
    P = {}
    for l in open('prof_%s.txt' % k): a, h, c, t = l.split(); P[int(a, 16)] = (int(h), int(c), int(t))
    W = words(image(k)); cnt = {}; L = []; tot = sum(v[0] for v in P.values())
    for a, (h, c, t) in P.items():
        i = dec(W[(a - 0x4000) >> 2])
        if i.op in BR:
            q = 'cond' if i.op in CONDBR else 'ret' if i.op == 'bi' else 'call' if i.op in ('brsl', 'bisl') else 'jump'; r = cnt.setdefault(q, [0, 0, 0, 0]); r[0] += 1; r[1] += h; r[2] += t; m = min(t, h - t) if q == 'cond' else 0; r[3] += m
            if q == 'cond': L.append((m, h, t, a, i))
    print(k, 'dynamic', tot, {q: 'static %d executed %d taken %d minority side %d' % tuple(r) for q, r in cnt.items()})
    L.sort(key=lambda x: -x[0]); s = 0; T = sum(x[0] for x in L)
    for m, h, t, a, i in L[:45]: s += m; print('   %x %-24s executed %6d taken %6d minority %6d (%.0f %%)  sum %.0f %%' % (a, text(i, a), h, t, m, 100 * m / h, 100 * s / T))
