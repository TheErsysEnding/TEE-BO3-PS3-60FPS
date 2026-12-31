"""the corner programs of the four passes as text (from the recorded picture) and what they put out"""
import sys, struct; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import pm, vpdis
P = {0x31fcf40: 'fz', 0x31dc980: 'cc', 0x31dcd00: 'cn', 0x31c7840: 'fx'}; f = lambda v: struct.unpack('>f', struct.pack('>I', v))[0]
m = pm.M('frame2', None); VP = {}; CC = {}; cl = 0; ld = 0; G = {}; done = set()
for a, me, V in pm.walk(m, pm.best(m)):
    if isinstance(me, str): break
    if me >= 0x20000: continue
    ni = me >> 16; me &= 0xffff
    for i, v in enumerate(V):
        x = me if ni else me + 4 * i
        if x == 0x1e9c: ld = 4 * v; continue
        if 0xb80 <= x < 0xc00: VP[ld] = v; ld += 1; continue
        if x == 0x1efc: cl = 4 * v; continue
        if 0x1f00 <= x < 0x1f80: CC[cl] = v; cl += 1; continue
        G[x] = v
        if x == 0x1808 and v == 0:
            p = G.get(0x8e4, 0); q = p & ~3
            if p & 3 == 1 and q in P and P[q] not in done:
                done.add(P[q]); s = 4 * G.get(0x1ea0, 0); w = [VP.get(s + k, 0) for k in range(4 * 24)]; print('==', P[q], 'start', s // 4)
                n = next(k for k in range(24) if w[4 * k + 3] & 1) + 1
                for t in range(n): print('  ', t, vpdis.dec(w[4 * t:4 * t + 4])[0])
                import re
                cs = sorted({int(c) for t in range(n) for c in re.findall(r'c\[(\d+)', vpdis.dec(w[4 * t:4 * t + 4])[0])}); print('   constants', {c: ['%.9g' % f(CC.get(4 * c + j, 0)) for j in range(4)] for c in cs})
