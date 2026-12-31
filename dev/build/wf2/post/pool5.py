"""pool5.py: the pixel programs that get the depth copy (code picture 14): unit, does the program really read it, materials that use it"""
from pool4 import *; from fx import text, words
P = collections.defaultdict(lambda: [set(), set()]); TS = collections.defaultdict(set)
for ts, i, q in passes():
    w = u(q, 10); n = sum(rd(q + 12, 4))
    for k in range(n):
        a, b = u(w[9] + 8 * k, 2)
        if a >> 24 == 5 and a >> 16 & 255 == 1 and b == 0x14: P[w[2]][0].add(a & 0xffff); P[w[2]][1].add(i); TS[w[2]].add(ts)
M = collections.defaultdict(list)
for g in pool(6)[0]: M[u(g + 24)].append(name(u(g)))
for p, (un, te) in sorted(P.items(), key=lambda x: name(u(x[0]))):
    ms = [m for t in TS[p] for m in M.get(t, [])]; x = u(p, 4); print('%-50s item %x key %x code %x len %x unit %s techniques %s: %d materials' % (name(u(p)), p, x[1], x[2], x[3], sorted(un), sorted(te), len(ms)), ms[:5])
