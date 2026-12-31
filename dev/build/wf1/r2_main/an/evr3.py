"""for every call out of 98e90: which table users can be reached, without the error/quit functions; and the same for the functions of the window between 20b28 and 16e7a8"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); F = users(0xf36780, 0xf36880); T = set(X) | set(D1) | set(D2) | set(F)
STOP2 = STOP + (0x5b9398, 0x5b923c, 0x246808, 0x58ed88, 0x5afbac, 0x5b4ac0, 0x5e7450, 0x95762c, 0x957210, 0x58f580, 0x58f774, 0x5af550, 0x5af154, 0x5af328, 0x1eccac)
kind = lambda x: ''.join(k for k, s in (('n', X), ('d', D1), ('h', D2), ('b', F)) if x in s)
print('NODE users', ' '.join('%x' % x for x in sorted(X))); print('DOBJ', ' '.join('%x' % x for x in sorted(D1))); print('HANDLE', ' '.join('%x' % x for x in sorted(D2)))
for t in sorted({t for a, t in SITES[0x98e90]}):
    P = reach(t, STOP2); h = [x for x in P if x in T]; ind = sum(I[x] for x in P)
    print('%x: %d functions, %d indirect; %s' % (t, len(P), ind, ' | '.join(kind(x) + ' ' + path(P, x)[:170] for x in sorted(h)[:9])))
