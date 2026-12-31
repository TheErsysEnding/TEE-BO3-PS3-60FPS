import sys, collections; from pic import *
s = sys.argv[1]; m = pic(s, nuge=0); C = collections.Counter()
def f(a):
    def g(mm): C['%x' % a] += 1; return 'original'
    return g
for a in (0x16e7a8, 0x16e7c4, 0x96d90, 0xe48d0, 0xe4a80, 0xe4ab8, 0xe5168, 0xe4c28, 0xe5714, 0xe506c, 0xe5404, 0xe5018, 0xe4b20, 0xe5630, 0x61e378, 0xe5094, 0xe597c, 0xe57bc, 0xe4d2c): m.hook(a, py=f(a), log=False)
m.hook(0x41d668, stop=True); r = go(m); print(s, m.where(r)[:160], r.n); print(C.most_common(40)); m.close()
