"""PPE jobs and other threads' functions: can they reach the animation nodes / objects / handles / own bits?"""
import sys; QQ = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); F = users(0xf36780, 0xf36880); T = set(X) | set(D1) | set(D2) | set(F)
STOP2 = STOP + (0x5b9398, 0x5b923c, 0x246808, 0x58ed88, 0x5afbac, 0x5b4ac0, 0x5e7450, 0x95762c, 0x957210, 0x58f580, 0x58f774, 0x5af550, 0x5af154, 0x5af328, 0x1eccac)
kind = lambda x: ''.join(k for k, s in (('n', X), ('d', D1), ('h', D2), ('b', F)) if x in s)
for q in QQ:
    f = fs(int(q, 16)); P = reach(f, STOP2); h = [x for x in P if x in T]; ind = [x for x in P if I[x]]
    print('%x: %d functions, %d indirect; %s' % (f, len(P), sum(I[x] for x in P), ' | '.join(kind(x) + ' ' + path(P, x)[:150] for x in sorted(h)[:7])))
