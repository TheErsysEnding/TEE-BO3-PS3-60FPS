"""view1.py: camera data of the effect jobs and the view parameters in the snapshots: search the FxCamera (place, direction) and the projection"""
import sys, struct, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap('fire'); u = S.u32
FE = u(0xe0be58); print('front end', '%x' % FE)
fl = lambda a, n: np.frombuffer(S.rd(a, 4 * n), '>f4')
# projection matrices: 960x720 view: 1/tan = 480/565 -> x scale = 565/480 = 1.1773, y = 753.4/360 = 2.0928
for b, l, m, o in S.R:
    if b >= 0x40000000 or l < 64: continue
    x = np.frombuffer(m[o:o + (l & ~3)], '>f4'); k = np.nonzero((np.abs(x[:-6] - 1.1773) < .004) & (np.abs(x[5:-1] - 2.0928) < .008))[0]
    for i in k[:20]: print('projection at %x' % (b + 4 * i), x[i:i + 16])
