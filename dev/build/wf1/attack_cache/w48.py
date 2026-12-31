import sys, struct; sys.path.insert(0,'@BO3@/build/wf1/r2_waitscene')
from snapmem import Snap
for n in ('r20c','fire'):
    M = Snap(n); print('==', n)
    for a in (0xe48d80, 0xe48dc0, 0xe48e00):
        print('%x: ' % a, ' '.join('%08x' % x for x in M.us(a, 16)))
    # slots of the kernel (6 x 128) : argument of the workload
    for a in range(0xe46900, 0xe46980, 16):
        w = M.us(a,4)
        if any(w): print('%x: ' % a, ' '.join('%08x' % x for x in w))
