"""elem.py [snap]: element definitions of all effects in memory: which bytes of the 0x21c are never used, types, cells, materials per element"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/fpload')
import numpy as np
from snapmem import Snap
S = Snap(sys.argv[1] if len(sys.argv) > 1 else 'fire'); PT = 0x14f2780
p, sz, n, a, b, fr = [S.u32(PT + 24 * 39 + 4 * k) for k in range(6)]; free = set(); q = fr
while p <= q < p + sz * n and q not in free: free.add(q); q = S.u32(q)
E = []
for i in range(n):
    x = p + sz * i
    if x in free: continue
    t = S.u32(x + 0x1c); c = [S.u32(x + 8) >> 16, S.u32(x + 8) & 0xffff, S.u32(x + 12) >> 16, S.u32(x + 12) & 0xffff]
    for k in range(sum(c)): E.append((x, k, t + 0x21c * k))
if __name__ == '__main__':
    A = np.array([np.frombuffer(bytes(S.rd(e, 0x21c)), np.uint8) for x, k, e in E]); print('effects', n - len(free), 'elements', len(E), A.shape)
    ty = A[:, 0xc8]; print('byte c8 (type):', sorted(collections.Counter(ty.tolist()).items())); v = A[:, 0xc9]; print('byte c9 (materials):', sorted(collections.Counter(v.tolist()).items()))
    nz = (A != 0).sum(0); z = np.nonzero(nz == 0)[0]; r = []
    for o in z:
        if r and r[-1][1] == o: r[-1][1] = o + 1
        else: r.append([o, o + 1])
    print('bytes that are 0 in every element:', ' '.join('%x-%x' % (a, b - 1) for a, b in r))
    for t in sorted(set(ty.tolist())):
        B = A[ty == t]; z = np.nonzero((B != 0).sum(0) == 0)[0]; r = []
        for o in z:
            if r and r[-1][1] == o: r[-1][1] = o + 1
            else: r.append([o, o + 1])
        print('type %d (%d): always 0:' % (t, len(B)), ' '.join('%x-%x' % (a, b - 1) for a, b in r if b - a >= 4))
