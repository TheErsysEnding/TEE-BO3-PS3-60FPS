"""tree2.py fn [min ms] : call tree below a function, fire and calm side by side (main thread)"""
import sys, os; os.environ.setdefault('BUILD', 'bo3zmt34m'); sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/build/wf1/r2_main'); A = sys.argv[1:]; sys.argv = ['x']
_A = A
from csites import *
A = _A; root = int(A[0], 16); mn = float(A[1]) if len(A) > 1 else .01; th = A[2] if len(A) > 2 else 'main'; TR = {}
R = [load(n, th) for n in ('v20_1', 'v20_0')]
for i, (P, us) in enumerate(R):
    for r in P:
        sl = r[0] >> 31; c = prof.chain([int(r[0]) & 0x7fffffff] + [int(x) for x in r[1:]])[::-1]
        if root not in c: continue
        t = TR
        for k, f in enumerate(c[c.index(root):]):
            t = t.setdefault(f, {}); q = t.setdefault('n', [0, 0, 0, 0]); q[2 * i] += us; q[2 * i + 1] += us * sl
def show(t, lv):
    for f, u in sorted(((f, u) for f, u in t.items() if f != 'n'), key=lambda x: -max(x[1]['n'][0], x[1]['n'][2])):
        q = u['n']
        if max(q[0], q[2]) < mn: continue
        o = [q[j] - sum(v['n'][j] for g, v in u.items() if g != 'n') for j in range(4)]
        print('%s%s   %.3f / %.3f%s   self %.3f / %.3f' % ('  ' * lv, prof.nm(f), q[0], q[2], ' (asleep %.3f / %.3f)' % (q[1], q[3]) if q[1] + q[3] > 0.002 else '', o[0], o[2])); show(u, lv + 1)
show(TR, 0)
