"""the colour cube program with its patched numbers in three recordings: same numbers? And where the source texture and the target lie, who else writes the target"""
from pm import *; from fx import *
R = {}
for r in ('hf0', 'hf1', 'frame1'):
    m = M(r, None); L = []
    for a, st, k, G, x in full(m):
        if k in ('DRAW', 'CLEAR') and G.get(0x210, 0) == 0x2e50000:
            p = G[0x8e4]; b = m.rd((0xc0000000 if p & 3 == 1 else 0x30000000) + (p & ~3), 4096); n = words(b)[1]; R[r] = b[:n]
            print(r, st, k, 'FP %x' % p, 'tex0 %x' % G[0x1a00], 'len', n, 'fnv %x' % fnv(b[:n]), 'const', [round(struct.unpack('>f', struct.pack('>I', x['C'].get(467 * 4 + j, 0)))[0], 6) for j in range(4)] if k == 'DRAW' else '')
import re
nums = lambda b: [q for w, q in words(b)[0] if q]
a, b = R['hf0'], R['hf1']; print('hf0 = hf1:', a == b)
ta, tb = text(a), text(b)
for s, t in zip(ta, tb):
    if s != t: print('   ', s, '|', t)
print('\n'.join(text(R['hf0'])))
