"""added.py snap: the follow-up jobs of the figure jobs with their data words"""
import sys; from cachetest import *
s = sys.argv[1]; m, A, w, l, t = one(s, 1, 0); J, a = table(l); print(w, len(a))
open('added_%s.txt' % s, 'w', newline='\n').write('\n'.join(a))
import collections
C = collections.Counter(x.split()[6] for x in a); print(C)
for k in C:
    for x in [q for q in a if q.split()[6] == k][:4]: print(x[:400])
rec = lambda p: [m.r32(p + 4 * i) for i in range(12)]
for k in C: print(k, ['%x' % x for x in rec(int(k, 16))])

import pickle
O = {}
for x in a:
    f = x.split(); d = f[6]; ar = [int(q, 16) for q in f[f.index('args') + 1:]]
    L = ar[1:9] if d == 'e0d060' else ar[:1] if d in ('e0d000', 'e0d030') else []
    n = 92 if d == 'e0d060' else 140
    for p in L:
        if p: O[(d, p)] = [m.r32(p + 4 * i) for i in range(n // 4)]
pickle.dump(O, open('orders_%s.bin' % s, 'wb'))
for d in ('e0d000', 'e0d030', 'e0d060'):
    q = [v for (k, p), v in sorted(O.items()) if k == d]; print(d, len(q))
    for v in q[:3]: print('   ', ' '.join('%x' % x for x in v))
m.close()
