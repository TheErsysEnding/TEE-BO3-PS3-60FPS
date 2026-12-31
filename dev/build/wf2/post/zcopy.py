"""who reads the depth copy ca0000 (frame2): draws, programs, pixels of the bounding boxes"""
from pm import *; from fx import *; import collections
rec = (sys.argv + ['frame2'])[1] if len(sys.argv) > 1 else 'frame2'
m = M('frame2', None); P = collections.OrderedDict(); n = 0; st0 = collections.Counter()
for a, st, k, G, x in full(m):
    if k != 'DRAW': continue
    for t in range(16):
        if G.get(0x1a0c + 32 * t, 0) >> 31 and G.get(0x1a00 + 32 * t, 0) & 0xffffff00 == 0xca0000 and G.get(0x1a04 + 32 * t, 0) & 3 == 1:
            p = G[0x8e4]; b = m.rd((0xc0000000 if p & 3 == 1 else 0x30000000) + (p & ~3), 16384); w, l = words(b); us = [i for i, (q, kk) in enumerate(w) if OPN(q[0] >> 24 & 63) in ('TEX', 'TXP', 'TXL') and q[0] >> 17 & 15 == t] if 0 else [i for i, s in enumerate(text(b[:l])) if ' tex%d' % t in s]
            P.setdefault((st[-1] if st else None, fnv(b[:l])), []).append((a, t, len(w), us, l, p)); st0[st[-1] if st else None] += 1
print('draws with the depth copy bound:', dict(st0)); 
for (s, h), L in P.items(): print('step', s, 'program %016x' % h, 'draws', len(L), 'unit', L[0][1], 'instructions', L[0][2], 'reads at', L[0][3])
k = list(P)[0]; b = m.rd((0xc0000000 if P[k][0][5] & 3 == 1 else 0x30000000) + (P[k][0][5] & ~3), 16384); print('\n'.join(text(b[:words(b)[1]])))
