"""vertex programs and constants of the full-screen draws (steps 23, 45, 46) of frame1"""
import sys; ARG = sys.argv[1:]; sys.argv = ['x']
from pm import *; import vpdis
m = M('frame1', None); start = best(m); base, slot, ng = m.h[14], m.h[15], 48; VP = np.zeros((544, 4), np.uint32); ld = 0; C = {}; cl = 0; st = []; G = {}; n = 0; last = None; W = set(int(x) for x in (ARG[0].split(',') if ARG else ('23', '45')))
f = lambda x: struct.unpack('>f', struct.pack('>I', x))[0]
for a, me, V in walk(m, start):
    if isinstance(me, str): break
    if me >= 0x20000: continue
    ni = me >> 16; me &= 0xffff
    if me == 0x1800:
        k = (V[0] >> 4 & 0xfffff) - base - slot * 96
        if 0 <= k < 96:
            if k & 1: st and st[-1] == k >> 1 and st.pop()
            else: st.append(k >> 1)
        continue
    for i, v in enumerate(V):
        x = me if ni else me + 4 * i
        if x == 0x1e9c: ld = v * 4; continue
        if 0xb80 <= x < 0xc00: VP.reshape(-1)[ld % 2176] = v; ld += 1; continue
        if x == 0x1efc: cl = v * 4; continue
        if 0x1f00 <= x < 0x1f80: C[cl] = v; cl += 1; continue
        G[x] = v
        if x == 0x1808 and v == 0 and st and st[-1] in W:
            s = G[0x1ea0]; L = []; n += 1
            for q in range(s, min(s + 200, 540)):
                L.append(vpdis.dec([int(z) for z in VP[q]]))
                if VP[q, 3] & 1: break
            key = str(L); print('== step %d draw to %x FP %x start %d, inputs %x outputs %x' % (st[-1], G.get(0x210, 0), G[0x8e4], s, G.get(0x1ff0, 0), G.get(0x1ff4, 0)))
            if key != last: print('\n'.join(str(y) for y in (L[0] if isinstance(L, tuple) else L)))
            last = key; use = sorted(set(int(q) for q in __import__('re').findall(r'c\[?(\d+)', key))); print('   constants', {u: [round(f(C.get(4 * u + j, 0)), 7) for j in range(4)] for u in use if 4 * u in C})
