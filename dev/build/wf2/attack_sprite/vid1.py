"""vid1.py: globals of the main program that hold 960 and 720 (or 1280 and 720) next to each other"""
import sys, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap('fire'); H = []
print([('%x' % b, '%x' % l) for b, l, m, o in S.R][:40])
for b, l, m, o in S.R:
    if b >= 0x40000000: continue
    for p in range(0, l, 1 << 24):
        n = min(1 << 24, l - p); x = np.frombuffer(m[o + p:o + p + (n & ~3)], '>u4')
        for A, B in ((960, 720), (1280, 720)):
            k = np.nonzero((x[:-1] == A) & (x[1:] == B))[0]
            for i in k[:60]: H.append((b + p + 4 * int(i), [int(v) if v < 100000 else '%x' % v for v in x[max(0, i - 4):i + 8]]))
print(len(H))
for h in sorted(H, key=lambda q: q[0]): print('%x' % h[0], *h[1:])
