"""which functions inside physics (6753ac) call something that leads to a change of animation trees / objects, level by level from the bottom"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); sys.argv = ['x', '0-1']; from reach import *
STOP = (0x5b0068, 0x246b28, 0x5afa54, 0x5ad748, 0x1bda44, 0x1a9cc4); M = {0x5b8c78, 0x5b8e90, 0x5b8f70, 0x5b9068, 0x6346c0, 0x63545c, 0x636224, 0x638e24, 0x639660}
f = 0x6753ac; P = {f: None}; q = [f]
while q:
    x = q.pop(0)
    for y in G.get(x, ()):
        if y not in P and y not in STOP: P[y] = x; q.append(y)
B = set(M); lead = {}
ch = True
while ch:
    ch = False
    for x in P:
        if x in B: continue
        t = [y for y in G.get(x, ()) if y in B]
        if t: B.add(x); lead[x] = t; ch = True
for x in sorted(lead): print('%x -> %s' % (x, ' '.join('%x' % y for y in sorted(set(z for z in G[x] if z in B)))))
