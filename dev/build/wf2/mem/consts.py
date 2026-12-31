"""consts.py rec step...: which vertex constants are loaded between two draws (first number + count in groups of 4 words), as a histogram per step"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1]; SH = [int(x) for x in sys.argv[2:]]; m = Mem(rec); H = starts(m); base, slot, ng = m.h[14], m.h[15], len(NAMES)
for s in H:
    T = {k: collections.Counter() for k in SH}; W = {k: collections.Counter() for k in SH}; st = []; n = 0; cur = []; nd = collections.Counter(); same = collections.Counter(); last = {}
    for a, me, V in walk(m, s):
        n += 1
        if isinstance(me, str): break
        if me >= 0x20000: continue
        x = me & 0xffff
        if x == 0x1800:
            q = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= q < 2 * ng:
                if q & 1:
                    if st and st[-1] == q >> 1: st.pop()
                    if q in (1, 3): break
                else: st.append(q >> 1)
                continue
        k = st[-1] if st else 99
        if x == 0x1efc:
            cur.append((V[0], (len(V) - 1) / 4))
            for i in range((len(V) - 1) // 4):
                c = V[0] + i; v = tuple(V[1 + 4 * i:5 + 4 * i]); same[k] += last.get(c) == v; last[c] = v
                if k in SH: W[k][c] += 1
        if x == 0x1808 and V[0]:
            if k in T: T[k][tuple(cur)] += 1; nd[k] += 1
            cur = []
    if n < 1000: continue
    for k in SH:
        tot = sum(W[k].values()); print('== step %d %s: %d draws, %d constants of 4 numbers loaded, %d of them (%.0f %%) with the value they already had' % (k, NAMES[k], nd[k], tot, same[k], 100 * same[k] / max(1, tot)))
        for c, q in T[k].most_common(14): print('  %5d draws: %s' % (q, ' '.join('%x+%g' % z for z in c) or 'nothing'))
        print('   most loaded:', ' '.join('%x:%d' % z for z in W[k].most_common(24)))
    break
