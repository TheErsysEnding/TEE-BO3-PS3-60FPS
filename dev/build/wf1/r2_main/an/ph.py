import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); sys.argv = ['x', '0-1']; from xwr import *
X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); T = set(X) | set(D1) | set(D2); STOP = (0x5b0068, 0x246b28, 0x5afa54, 0x5ad748, 0x1bda44, 0x1a9cc4)
for f in (0x6753ac, 0x91d0c, 0x4197d0, 0x14d240, 0x16b608):
    P = {f: None}; q = [f]
    while q:
        x = q.pop(0)
        for y in G.get(x, ()):
            if y not in P and y not in STOP: P[y] = x; q.append(y)
    # all functions inside the reach that call a table user directly
    C1 = collections.defaultdict(list)
    for x in P:
        if x in T: continue
        for y in G.get(x, ()):
            if y in T: C1[y].append('%x' % x)
    print('%x' % f)
    for y in sorted(C1): print('   %x %s%s%s from %s' % (y, 'N' if y in X else '', 'D' if y in D1 else '', 'H' if y in D2 else '', ' '.join(C1[y][:14])))
