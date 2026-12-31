"""recs.py SNAP: the records for the shortener (ca..) that the running game left in memory and that belong to effect_simple programs: complete or partial, which constants, constant 0"""
import sys, struct, collections, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap(sys.argv[1]); u = S.u32; PT = 0x14f2780; ep, sz, en, a, b, q = [u(PT + 24 * 7 + 4 * k) for k in range(6)]; TP = {}
for i in range(en):
    x = ep + sz * i; n = u(x)
    if S.ok(n, 28) and S.rd(n, 18) == b'effect_simple.hlsl': TP[u(x + 4)] = S.cs(n, 40)[19:27]
C = collections.Counter(); L = []
for b, l, m, o in S.R:
    if b >= 0x40000000: continue
    x = np.frombuffer(m[o:o + l // 16 * 16], '>u4').reshape(-1, 4); k = np.nonzero((x[:, 0] >> 24 == 0xca) & np.isin(x[:, 2], list(TP)))[0]
    for i in k:
        w = [int(v) for v in x[i]]; mk = [int(v) for v in x[i + 1]]; bits = [j for j in range(128) if mk[j >> 5] >> (31 - (j & 31)) & 1]; cn = (w[1] >> 8) & 255; full = w[1] & 255
        c0 = struct.unpack('>4f', bytes(m[o + 16 * int(i) + 32:o + 16 * int(i) + 48])) if bits and bits[0] == 0 else None
        L.append((b + 16 * int(i), TP[w[2]], full, cn, bits, c0, w)); C[b, TP[w[2]], full, tuple(bits)] += 1
print(len(L), 'records'); 
for k, v in sorted(C.items()): print('region %x %s %s constants %s: %d' % (k[0], k[1], 'complete' if k[2] else 'partial', list(k[3]), v))
for r in L[:14]: print('%x %s full %d count %d %s constant 0 %s  %s' % (r[0], r[1], r[2], r[3], r[4], r[5], ' '.join('%08x' % v for v in r[6])))
