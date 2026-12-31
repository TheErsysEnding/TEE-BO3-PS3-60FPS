"""dyn.py: the words of the assets that change a lamp list AND that differ between r20 and fire (minutes apart) = things that change while the game runs; plus the words near by"""
import numpy as np, glob
z = set((0x30000000 + 4 * np.load('dep/adiff.npy').astype(np.int64)).tolist()); T = {}
for f in glob.glob('dep/dep_*.txt'):
    for l in open(f):
        q = l.split()
        if len(q) == 5: a = int(q[0], 16); T.setdefault(a, []).append((int(q[3]), f[8:-4], q[1]))
A = [a for a in T if a >= 0x30000000]; print('asset words tested', len(A), 'of them different in the two snapshots', sorted('%x(%s)' % (a, ''.join(str(x[0]) for x in T[a])) for a in A if a in z)[:80])
