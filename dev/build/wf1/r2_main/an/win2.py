"""window between the two physics waits and the animation step: which users of nodes / objects / handles / bits can be reached (corrected call graph)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); F = users(0xf36780, 0xf36880); T = set(X) | set(D1) | set(D2) | set(F)
STOP2 = STOP + (0x5b9398, 0x5b923c, 0x246808, 0x58ed88, 0x5afbac, 0x5b4ac0, 0x5e7450, 0x95762c, 0x957210, 0x58f580, 0x58f774, 0x5af550, 0x5af154, 0x5af328, 0x1eccac)
kind = lambda x: ''.join(k for k, s in (('n', X), ('d', D1), ('h', D2), ('b', F)) if x in s)
def show(t, name=''):
    P = reach(t, STOP2); h = [x for x in P if x in T]; ind = [x for x in P if I[x]]
    print('%s%x: %d functions, %d indirect; %s' % (name, t, len(P), sum(I[x] for x in P), ' | '.join(kind(x) + ' ' + path(P, x)[:150] for x in sorted(h)[:7])))
print('== steps of the scene 16e2c0..16e7a8')
for a, t in sorted(SITES[0x16dee0] + SITES[fs(0x16e4f4)] + SITES[fs(0x16e7a0)]):
    if 0x16e2b8 <= a < 0x16e7ac: show(fs(t), '%x -> ' % a)
print('== physics')
for f in (0x209b8, 0x1b7d0, 0x1bfa8, 0x1aaa8, 0x673fc0, 0x65a648, 0x676a24, 0x6769a8, 0x676a20, 0x65a958, 0x65a6b0, 0x6688e4, 0x6687dc, 0x674ea8, 0x6753ac): show(fs(f), '%x: ' % f)
