import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); F = users(0xf36780, 0xf36880); T = set(X) | set(D1) | set(D2) | set(F)
print('users: nodes %d dobj %d handles %d bits %d' % (len(X), len(D1), len(D2), len(F)), 'bits:', ' '.join('%x' % f for f in sorted(F)))
for f in [int(x, 16) for x in sys.argv[1:]] or (0x9c0c4, 0x1bcb1c, 0x10d64c, 0x1bd07c, 0x98e90):
    P = reach(f, STOP); ind = [x for x in P if I.get(x)]; h = [x for x in P if x in T]
    print('%x: %d functions, with indirect calls: %s; table users: %d %s' % (f, len(P), ' '.join('%x(%d)' % (x, I[x]) for x in ind[:14]), len(h), ' | '.join(path(P, x)[:150] for x in sorted(h)[:14])))
