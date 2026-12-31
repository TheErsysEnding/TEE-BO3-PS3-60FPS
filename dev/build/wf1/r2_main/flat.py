"""flat.py [n] : functions with the most own (awake) time on the main thread, all threads beside it, fire / calm"""
import sys; A = sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf1/r2_main')
from csites import *
import json
T = {}
for i, n in enumerate(('v20_1','v20_0')):
    for th in json.load(open(prof.D + n + '.prj'))['threads']:
        P, us = load(n, th)
        for r in P:
            if int(r[0]) >> 31: continue
            f = prof.chain([int(r[0]) & 0x7fffffff, 0])[0]; q = T.setdefault(f, {}); k = (th, i); q[k] = q.get(k, 0) + us
ths = ['main', 'server', 'helper'] + [t for t in json.load(open(prof.D + 'v20_1.prj'))['threads'] if t not in ('main', 'server', 'helper')]
print('threads', ths)
def v(q, t, i): return q.get((t, i), 0)
L = sorted(T.items(), key=lambda x: -(v(x[1], 'main', 0) + v(x[1], 'main', 1)))[:int(A[0]) if A else 70]
for f, q in L: print('%-46s main %.3f/%.3f  server %.3f/%.3f  helper %.3f/%.3f  rest %.3f/%.3f' % (prof.nm(f)[:46], v(q, 'main', 0), v(q, 'main', 1), v(q, 'server', 0), v(q, 'server', 1), v(q, 'helper', 0), v(q, 'helper', 1), sum(v(q, t, 0) for t in ths[3:]), sum(v(q, t, 1) for t in ths[3:])))
