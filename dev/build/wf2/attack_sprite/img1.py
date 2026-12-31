"""img1.py SNAP: the pictures of the effect elements: whole records, streaming class (bits 17..18 of the 64 bit word at +24), sizes; how many pictures of all kinds are streamed"""
import sys, collections; A = sys.argv[1:]; sys.argv = ['x', A[0] if A else 'fire']; sys.path[:0] = ['@BO3@/build/wf2/mem']
from elem2 import *
PT = 0x14f2780
p, sz, n, a, b, fr = [S.u32(PT + 24 * 10 + 4 * k) for k in range(6)]; print('image pool %x size %x count %d' % (p, sz, n))
free = set(); q = fr
while p <= q < p + sz * n and q not in free: free.add(q); q = S.u32(q)
C = collections.Counter(); 
for i in range(n):
    x = p + sz * i
    if x in free: continue
    d = S.u32(x + 24) << 32 | S.u32(x + 28); C[d >> 17 & 3] += 1
print('all pictures by class', C, 'used', n - len(free), 'streamed list', S.u32(0xe0ca50))
use = {}
for x, k, e, ty, ms in el:
    for m in ms:
        for h, i in imgs(m):
          if S.ok(i, 56): use.setdefault(i, set()).add((h, m))
C = collections.Counter()
for i in use:
    d = S.u32(i + 24) << 32 | S.u32(i + 28); C[d >> 17 & 3, d >> 12 & 1] += 1
print('pictures of effects by class', C)
for i in sorted(use, key=lambda i: -len(use[i]))[:int(A[1]) if len(A) > 1 else 25]:
    print('%x' % i, S.cs(S.u32(i))[:44].ljust(44), ' '.join('%08x' % w for w in S.words(i, sz // 4)), 'hashes', {'%08x' % h for h, m in use[i]}, len(use[i]))
