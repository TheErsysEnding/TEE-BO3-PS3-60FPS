"""edges.py lo hi [lo hi ..]: calls that enter an address range from outside: target <- callers"""
import sys, collections; sys.path.insert(0, '@BO3@/src')
from elfppc import Elf
import bisect
E = Elf('@BO3@/input/EBOOT.elf'); A = [int(x, 16) for x in sys.argv[1:]]; R = list(zip(A[::2], A[1::2])); inn = lambda a: any(x <= a < y for x, y in R)
fs = lambda a: E.starts[bisect.bisect_right(E.starts, a) - 1]
D = collections.defaultdict(set)
for i, w in enumerate(E.W):
    if w >> 26 == 18:
        a = E.B + 4 * i; t = E._t(a, w)
        if inn(t) and not inn(a) and t < E.end: D[t].add(fs(a))
for t in sorted(D): print('%x%s <- %s' % (t, '' if fs(t) == t else ' (in %x)' % fs(t), ' '.join('%x' % c for c in sorted(D[t]))))
