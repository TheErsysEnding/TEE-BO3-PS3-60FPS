"""randdiff2.py: the largest differences: the same pixels in both phases? what does the neighbourhood look like?"""
import numpy as np
D = '@BO3@/build/wf2/lead/shots/'; A = np.load(D + 'rand_alt.npy').astype(np.int16); B = np.load(D + 'rand_neu.npy').astype(np.int16)
a, b, c = A[1], A[3], B[3]; p, q, r, s = A[2], B[0], B[1], B[2]      # phase 1: alt 1, alt 3, neu 3; phase 2: alt 2, neu 0 1 2
d1 = c - a; d2 = q - p; m1 = np.abs(d1).max(2); m2 = np.abs(d2).max(2); n1 = np.abs(b - a).max(2); n2 = np.maximum(np.abs(r - q).max(2), np.abs(s - q).max(2))
print('noise inside phase 1 (alt/alt) %d, phase 2 (neu/neu) %d pixels > 0' % ((n1 > 0).sum(), (n2 > 0).sum()))
S1 = m1 * (n1 == 0); S2 = m2 * (n2 == 0); print('differences without noisy pixels: phase 1', [int((S1 > t).sum()) for t in (0, 1, 2, 4, 8)], 'phase 2', [int((S2 > t).sum()) for t in (0, 1, 2, 4, 8)], 'same pixel in both > 0:', int(((S1 > 0) & (S2 > 0)).sum()), '> 2:', int(((S1 > 2) & (S2 > 2)).sum()))
ys, xs = np.nonzero((S1 > 4) | (S2 > 4))
for y, x in list(zip(ys, xs))[:40]: print('y %3d x %3d  phase 1: alt %s neu %s (diff %s)   phase 2: alt %s neu %s' % (y, x, a[y, x], c[y, x], d1[y, x], p[y, x], q[y, x]))
e = d1[(S1 > 0)]; print('phase 1: signs per channel: plus', (e > 0).sum(0), 'minus', (e < 0).sum(0)); print('difference values, channel 1:', np.unique(e[:, 1], return_counts=True))
