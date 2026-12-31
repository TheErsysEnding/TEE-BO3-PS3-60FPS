"""look4.py: who reads the picture memories (depth copy ca0000, scene f80000, depth 1260000 ...) as textures, by step and by program (only programs that really sample the unit)"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
from passlist import *; from fpdis import dec; import re
def go(name):
    m = Mem(name); O = rec(name, None); C = {}
    def rd(a, n):
        for b, l, x in m.R:
            if b <= a < b + len(x): return x[a - b:a - b + n]
    def units(fp):
        if fp not in C:
            b = rd(0xc0000000 + (fp & ~3), 0x2000); L = dec(b)[0] if b else []; C[fp] = set(int(u) for l in L for u in re.findall(r'tex(\d+)', l)), len(L)
        return C[fp]
    R = collections.OrderedDict(); T = {0xca0000: 'depth copy', 0xf80000: 'scene', 0x1260000: 'depth', 0x9c0000: 'colour2', 0x610000: '610000', 0x520000: '520000', 0x598000: '598000', 0x688000: '688000', 0x6b0000: '6b0000', 0x64c000: '64c000', 0x2e50000: 'cube', 0x6e0000: '3dhud'}
    for a, st, G, cnt in O:
        if cnt < 0: continue
        s = st[-1] if st else -1; u, n = units(G.get(0x8e4, 0))
        for i in range(16):
            o = 0x1a00 + 32 * i
            if G.get(o + 12, 0) >> 31 and G.get(o, 0) in T and G.get(o + 4, 0) & 3 == 1 and i in u:
                R.setdefault((T[G[o]], s), []).append((a, cnt, G.get(0x8e4, 0), i, G.get(o + 20, 0), G.get(o + 4, 0) >> 8 & 255, G.get(o + 8), n))
    for k, v in R.items(): print(name, k, len(v), 'draws', sum(x[1] for x in v), 'points; programs', len(set(x[2] for x in v)), v[:3])
    return O, R
for n in ('hf0', 'hf1'): go(n)
