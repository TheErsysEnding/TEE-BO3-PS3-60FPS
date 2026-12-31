"""glowprog.py: the programs of the small passes of the glow in frame1 / frame2 / frame3 (patched numbers) as text"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys; A = sys.argv[1:]; sys.argv = ['x']
from pm import *; from fx import text, words
for rec in A or ['frame1']:
    m = M(rec, None); s = best(m); G = {}; st = []; base, slot, ng = m.h[14], m.h[15], len(NAMES); seen = set(); n = 0
    for a, me, V in walk(m, s):
        if isinstance(me, str): break
        if me >= 0x20000: continue
        ni = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng: st.pop() if k & 1 and st else st.append(k >> 1) if not k & 1 else 0
        for i, v in enumerate(V):
            x = me if ni else me + 4 * i; G[x] = v
            if 45 in st and x == 0x1808 and v == 0:
                p = 0xc0000000 + (G[0x8e4] & ~3); n += 1
                if n in (4, 9) or (rec == 'frame1' and n in (5, 7, 8) and p not in seen):
                    seen.add(p); b = m.rd(p, 1200); print('==', rec, 'draw', n - 1, '%x' % p); print('\n'.join('   ' + t for t in text(b[:words(b)[1]])))
