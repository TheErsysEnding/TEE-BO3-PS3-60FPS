"""randdiff.py: where the pictures of the console differ with and without the sprite borders (lead/shots/rand_alt, rand_neu)"""
import numpy as np, sys
D = '@BO3@/build/wf2/lead/shots/'; A = np.load(D + 'rand_alt.npy').astype(np.int16); B = np.load(D + 'rand_neu.npy').astype(np.int16); print(A.shape, B.shape)
def cnt(x, y): d = np.abs(x - y).max(2); return tuple(int((d > t).sum()) for t in (0, 1, 2, 4, 8)) + (int(d.max()),)
for i in range(4): print('alt %d:' % i, ' '.join('alt%d %s' % (j, cnt(A[i], A[j])) for j in range(4) if j > i), '|', ' '.join('neu%d %s' % (j, cnt(A[i], B[j])) for j in range(4)))
for i in range(4): print('neu %d:' % i, ' '.join('neu%d %s' % (j, cnt(B[i], B[j])) for j in range(4) if j > i))
# pixels that are stable within alt and within neu, but different between them
sa = np.abs(A - A[:1]).max((0, 3)) if False else None
def stable(P, idx): Q = P[idx]; return (Q.max(0) - Q.min(0)).max(2)
best = [(cnt(A[1], A[3]), 1, 3)]
a, b = A[1], B[3]; d = (b - a); m = np.abs(d).max(2)
ys, xs = np.nonzero(m > 2); print('pixels > 2:', len(xs)); print(sorted(zip(ys.tolist(), xs.tolist()))[:60])
H = np.zeros((12, 16), int)
for y, x in zip(ys, xs): H[y // 60, x // 60] += 1
print(H); ys1, xs1 = np.nonzero(m > 0); H = np.zeros((12, 16), int)
for y, x in zip(ys1, xs1): H[y // 60, x // 60] += 1
print(H); print('sum of the difference per channel (neu - alt):', d.reshape(-1, 4).sum(0), 'mean of the differing pixels', d[m > 0].mean(0))
