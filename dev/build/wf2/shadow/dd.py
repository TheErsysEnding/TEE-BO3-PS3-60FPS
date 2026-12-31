"""dd.py from to [from to ...]: PPE code with full lines, 3 per row, without register saving"""
import sys; sys.path.insert(0, '@BO3@/src'); A = [int(x, 16) for x in sys.argv[1:]]; sys.argv = ['x']
from d import rng
sys.stdout.reconfigure(encoding='utf8', errors='replace')
for a, b in zip(A[::2], A[1::2]):
    print('== %x' % a); L = []
    for x, l in rng(a, b):
        if not l or l == 'nop': continue
        if '(r1)' in l and l.startswith(('std ', 'ld ')): continue
        if l.split()[0] in ('mflr', 'mtlr'): continue
        L.append('%x %s' % (x, ' '.join(l.split())))
    W = 58
    for i in range(0, len(L), 3): print(''.join('%-*s' % (W, l) for l in L[i:i + 3]).rstrip())
