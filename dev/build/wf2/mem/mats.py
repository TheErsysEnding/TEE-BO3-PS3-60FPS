"""mats.py snap: materials of the running game (pool type 6, 0x28 bytes): state words. Which ones blend?"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
S = Snap(sys.argv[1] if len(sys.argv) > 1 else 'fire'); PT = 0x14f2780
p, sz, n, a, b, fr = [S.u32(PT + 24 * 6 + 4 * k) for k in range(6)]; print('pool', hex(p), hex(sz), n, hex(a), hex(b), 'first free', hex(fr))
free = set(); q = fr
while p <= q < p + sz * n and q not in free: free.add(q); q = S.u32(q)
M = [p + sz * i for i in range(n) if p + sz * i not in free]; print('used', len(M))
if __name__ == '__main__':
    k = 0
    for x in M:
        w = [S.u32(x + 4 * i) for i in range(10)]; name = S.cs(w[0]) if S.ok(w[0]) else '?'
        if k < 14 or 'blood' in name and k < 40:
            print('%x %s' % (x, name[:60]), ' '.join('%08x' % v for v in w)); k += 1
            t = w[9]
            if S.ok(t, 64): print('       state', ' '.join('%08x' % v for v in S.words(t, 12)))
