"""parts.py: counterexample: movable things of several rigid parts (word 0 of the entry = -16 - number of parts): the second and later parts move, the comparison of 01:51 sees only the first one"""
from lab import *
import lab
P0 = 0x1001; tot = 0
for sn in ('r20', 'fire'):
    t = T(sn); m = t.m; seen = {}
    for i in range(4):
        for h, l in t.keys(i)[1]:
            if h >> 20 & 15 == 5: e = t.d + 4 * (l & 0xffff); seen.setdefault((e, h), []).append(i)
    N = {}
    for (e, h), L in seen.items(): c = -16 - (m.r32(e) - (1 << 32) if m.r32(e) >> 31 else m.r32(e)); N.setdefault(c, []).append((e, L, h))
    print(sn, 'number of parts: things', {c: len(x) for c, x in sorted(N.items())}); t.fresh()
    for c in sorted(N):
        for e, L, h in N[c]:
            for j in range(c):
                t.fresh(); t.go(P0); a = t.go(P0 + 1); w = e + 36 + 36 * j + 20; m.wf(w, m.rf(w) + 5.); b = t.go(P0 + 2); D = [t.go(P0 + k) for k in range(3, 20)]
                if not (a == () and set(b) == set(L)): tot += 1; print('   WRONG thing %08x at %x, part %d of %d moves by 5 units in the light of lamp %s: drawn %s, 17 pictures later still %s' % (h, e, j + 1, c, L, b, sorted({x for y in D for x in y})))
                else: lab.good += 1
    m.close()
print('ALL RIGHT' if not tot else 'WRONG: %d movements not seen, %d seen' % (tot, lab.good))
