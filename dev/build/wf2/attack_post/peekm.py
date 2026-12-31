"""peekm.py snap addr words [addr words ...]: words of a snapshot"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
S = Snap(sys.argv[1]); A = sys.argv[2:]
for a, n in zip(A[::2], A[1::2]):
    a = int(a, 16); n = int(n)
    for q in range(0, n, 8): print('%x: %s' % (a + 4 * q, ' '.join('%08x' % x for x in S.words(a + 4 * q, min(8, n - q)))))
    print()
