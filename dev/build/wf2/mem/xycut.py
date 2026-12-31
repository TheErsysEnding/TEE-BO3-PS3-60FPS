"""xycut.py: sparse effect pictures cut into K boxes by lines that run through empty texels (X-Y cut): part of the cell that is still drawn, for K = 1, 2, 4, 8, 16, 32; mg = margin in texels on every side of the content (1 texel for the filter + 3 pixels)"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from cells import *
import numpy as np, heapq
def pieces(M, mg, KS=(1, 2, 4, 6, 8, 12, 16, 24, 32), shared=False):
    H, W = M.shape; I = np.zeros((H + 1, W + 1), int); I[1:, 1:] = M.cumsum(0).cumsum(1)
    def tight(b):
        x0, y0, x1, y1 = b; S = M[y0:y1, x0:x1]
        if not S.any(): return None
        ys = np.nonzero(S.any(1))[0]; xs = np.nonzero(S.any(0))[0]; return (x0 + xs[0], y0 + ys[0], x0 + xs[-1] + 1, y0 + ys[-1] + 1)
    ar = lambda b: (min(W, b[2] + mg) - max(0, b[0] - mg)) * (min(H, b[3] + mg) - max(0, b[1] - mg)) if b else 0
    def split(b):
        """best cut of the tight box b along an empty strip of at least 2 mg texels"""
        x0, y0, x1, y1 = b; S = M[y0:y1, x0:x1]; best = (0, None)
        for ax in (0, 1):
            e = ~S.any(ax)                                  # ax 0: columns that are empty
            i = 0; n = len(e)
            while i < n:
                if not e[i]: i += 1; continue
                j = i
                while j < n and e[j]: j += 1
                if j - i >= 2 * mg:
                    s = (i + j) // 2; p = (tight((x0, y0, x0 + s, y1)), tight((x0 + s, y0, x1, y1))) if ax == 0 else (tight((x0, y0, x1, y0 + s)), tight((x0, y0 + s, x1, y1))); g = ar(b) - sum(ar(q) for q in p)
                    if g > best[0]: best = (g, p)
                i = j
        return best
    b = tight((0, 0, W, H)); r = {}
    if not b: return {k: 0.0 for k in KS}, []
    L = [(b, split(b))]; n = 1
    while True:
        a = sum(ar(q[0]) for q in L) / (W * H)
        for k in KS:
            if n <= k: r[k] = a
        i = max(range(len(L)), key=lambda i: L[i][1][0])
        if L[i][1][0] <= 0 or n >= max(KS): break
        p = L.pop(i)[1][1]; L += [(q, split(q)) for q in p]; n += 1
    return r, [q[0] for q in L]
if __name__ == '__main__':
    m = Mem('frame3')
    for off, w, h, five, cx, cy, use in ((0x430c700, 512, 256, 1, 4, 2, range(8)), (0x31a9680, 256, 256, 0, 4, 1, range(4)), (0x317eb80, 512, 512, 0, 2, 2, range(4)), (0x313c000, 512, 256, 0, 4, 2, (0, 1, 2)), (0x38c0680, 64, 64, 1, 1, 1, (0,)), (0x2fac380, 64, 64, 1, 1, 1, (0,))):
        A, C = dxt(m, off, w, h, five)[:2]; X = A > 0; H, W = h // cy, w // cx; print('%x cells %dx%d texels' % (off, W, H))
        for mg in (2, 3):
            for c in use:
                M = X[c // cx * H:(c // cx + 1) * H, c % cx * W:(c % cx + 1) * W]; r, L = pieces(M, mg); print('  margin %d cell %d: ' % (mg, c) + ' '.join('%d: %.2f' % x for x in r.items()), ' pieces', len(L), ' not empty %.2f' % M.mean())
