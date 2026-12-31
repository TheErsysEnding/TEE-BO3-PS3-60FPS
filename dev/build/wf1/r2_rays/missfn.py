"""missfn.py snap fn,fn.. [least cycles]: instructions of some functions that wait for memory (out of miss_<snap>.pkl): address, cycles in the picture, how often"""
import sys, pickle, bisect; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
L, tot = pickle.load(open('miss_%s.pkl' % A[0], 'rb')); m = rig(A[0], 'main'); F = m.fstarts(); lo = int(A[2]) if len(A) > 2 else 2500
for f in A[1].split(','):
    f = int(f, 16); e = int(F[F.searchsorted(f, 'right')]); X = sorted(x for x in L if f <= x[0] < e); print('%x: %.3f ms waiting: ' % (f, sum(x[1] for x in X) / 3192e3) + '  '.join('%x %d (%dx)' % (x[0], x[1], x[2]) for x in X if x[1] > lo))
m.close()
