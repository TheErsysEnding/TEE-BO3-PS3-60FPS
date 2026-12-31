"""which table users (animation nodes, objects) and which client entity bit field users can the event functions reach (9c0c4 = script notify, 98e90 = notes)? With the size of the biggest functions reached and those with indirect calls"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); sys.argv = ['x', '0-1']
from xwr import *
X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); F = users(0xf36780, 0xf36880); T = set(X) | set(D1) | set(D2) | set(F)
STOP = (0x5b0068, 0x246b28, 0x5afa54, 0x5ad748, 0x1bda44, 0x1a9cc4)
for f in (0x9c0c4, 0x1bcb1c, 0x1a7a48, 0x10d64c, 0x1c0fa4, 0x1bd07c, 0x98e90, 0x8ba48, 0x97158, 0x97394, 0x98284):
    P = {f: None}; q = [f]; ind = []
    while q:
        x = q.pop(0)
        if I.get(x): ind.append(x)
        for y in G.get(x, ()):
            if y not in P and y not in STOP: P[y] = x; q.append(y)
    h = [x for x in P if x in T]; print('%x: %d functions, with indirect calls: %s; table users: %d %s' % (f, len(P), ' '.join('%x(%d)' % (x, ORG.fend(x) - x) for x in ind[:12]), len(h), ' | '.join(path(P, x)[:120] for x in sorted(h)[:8])))
