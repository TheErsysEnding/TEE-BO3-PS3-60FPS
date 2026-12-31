"""who takes which numbered lock (original program): calls of 5ad828(place, number), number = last li r4 before the call"""
import sys, bisect; sys.path[:0] = ['@BO3@/src']; from elfppc import Elf; import numpy as np, collections, glob, os
P = os.environ.get('ORG') or '@BO3@/build/patch/zm_all10.elf'
E = Elf(P); W = np.array(E.W, dtype=np.int64); base = E.B; n = len(W); a = base + 4 * np.arange(n); br = (W >> 26) == 18; d = W & 0x3fffffc; d = np.where(d & 0x2000000, d - 0x4000000, d); t = a + d
ST = sorted(set(E.starts) | set(t[br & ((W & 1) == 1)].tolist()))
fs = lambda x: ST[bisect.bisect_right(ST, x) - 1]
def lastli(x, reg):
    for k in range(1, 16):
        w = int(W[(x - base) // 4 - k]); o = w >> 26
        if o == 14 and (w >> 21) & 31 == reg and not (w >> 16) & 31: return ((w & 0xffff) ^ 0x8000) - 0x8000
        if o == 18 and w & 1: return None
    return None
for T, reg in ((0x5ad828, 4), (0x629648, 3), (0x6296e8, 3), (0x629748, 3)):
    L = collections.defaultdict(list)
    for x in a[br & (t == T) & ((W & 1) == 1)].tolist(): L[lastli(x, reg)].append(x)
    print('%x' % T, sum(len(v) for v in L.values()), {k: len(v) for k, v in sorted(L.items(), key=lambda q: str(q[0]))} if len(L) < 90 else len(L))
    for k in (4, 40, 45): print('   lock', k, ' '.join('%x(%x)' % (x, fs(x)) for x in L.get(k, [])))
