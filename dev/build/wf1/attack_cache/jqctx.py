import sys, struct; sys.path.insert(0,'@BO3@/build/wf1/r2_waitscene')
from snapmem import Snap
for n in ('r20c','fire'):
    M = Snap(n); print('==', n)
    for a in range(0xe46400, 0xe46a80, 16):
        try: w = M.us(a, 4)
        except KeyError: continue
        if any(w): print('%x: ' % a, ' '.join('%08x' % x for x in w))
