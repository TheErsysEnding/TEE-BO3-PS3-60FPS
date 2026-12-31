"""quads.py: for the big sprites of frame3: part of the cell that must be drawn: box, best convex four corner shape inside the cell, hull; for the union of the current and the next picture"""
import sys, itertools; sys.path.insert(0, '@BO3@/build/wf2/mem')
from cells import *
def hull(P):
    P = sorted(set(map(tuple, P)))
    def h(Q):
        r = []
        for p in Q:
            while len(r) > 1 and (r[-1][0] - r[-2][0]) * (p[1] - r[-2][1]) - (r[-1][1] - r[-2][1]) * (p[0] - r[-2][0]) <= 0: r.pop()
            r.append(p)
        return r
    a, b = h(P), h(P[::-1]); return a[:-1] + b[:-1]
def area(Q): return abs(sum(Q[i][0] * Q[(i + 1) % len(Q)][1] - Q[(i + 1) % len(Q)][0] * Q[i][1] for i in range(len(Q)))) / 2
def pts(M, marg):
    """corner points of the texels > 0 with a margin, in parts of the cell"""
    H, W = M.shape; ys, xs = np.nonzero(M); r = []
    for y in range(H):
        x = xs[ys == y]
        if len(x): r += [(max(0, x.min() - marg) / W, max(0, y - marg) / H), (min(W, x.max() + 1 + marg) / W, max(0, y - marg) / H), (max(0, x.min() - marg) / W, min(H, y + 1 + marg) / H), (min(W, x.max() + 1 + marg) / W, min(H, y + 1 + marg) / H)]
    return r
def best(P, tol=1e-9, N=28):
    """smallest quadrilateral out of 4 tangent lines (directions of the hull edges and of the axes), corners inside the cell"""
    h = hull(P); D = [];
    for i in range(len(h)):
        a, b = h[i], h[(i + 1) % len(h)]; l = np.hypot(b[0] - a[0], b[1] - a[1])
        if l > 1e-6: D.append((l, np.arctan2(-(b[0] - a[0]), b[1] - a[1])))
    D = sorted(D, reverse=True)[:N]; A = np.array(sorted(set([round(x[1], 6) for x in D] + [0, np.pi / 2, -np.pi / 2, round(np.pi, 6)]))); n = np.stack([np.cos(A), np.sin(A)], 1); H = np.array(h); c = (H @ n.T).max(0); r = (9, None)
    for q in itertools.combinations(range(len(A)), 4):
        g = [(A[q[(i + 1) % 4]] - A[q[i]]) % (2 * np.pi) for i in range(4)]
        if max(g) >= np.pi - 1e-6: continue
        V = []
        for i in range(4):
            j = q[i]; k = q[(i + 1) % 4]; d = n[j][0] * n[k][1] - n[j][1] * n[k][0]; V.append(((c[j] * n[k][1] - c[k] * n[j][1]) / d, (n[j][0] * c[k] - n[k][0] * c[j]) / d))
        if min(min(v) for v in V) < -tol or max(max(v) for v in V) > 1 + tol: continue
        a = area(V)
        if a < r[0]: r = (a, V)
    return r, area(h)
if __name__ == '__main__':
    m = Mem('frame3')
    for off, w, h, five, cx, cy, use in ((0x430c700, 512, 256, 1, 4, 2, range(8)), (0x31a9680, 256, 256, 0, 4, 1, range(4)), (0x317eb80, 512, 512, 0, 2, 2, range(4)), (0x313c000, 512, 256, 0, 4, 2, (0, 1, 2)), (0x38c0680, 64, 64, 1, 1, 1, (0,)), (0x2fac380, 64, 64, 1, 1, 1, (0,))):
        A, C = dxt(m, off, w, h, five); X = (A if five else C.max(2)) > 0; H, W = h // cy, w // cx; r = []
        for c in use:
            q = []
            for n in ((c,), (c, min(c + 1, cx * cy - 1))):
                M = np.zeros((H, W), bool)
                for k in n: M |= X[k // cx * H:(k // cx + 1) * H, k % cx * W:(k % cx + 1) * W]
                P = np.array(pts(M, 1)); bx = np.ptp(P[:, 0]) * np.ptp(P[:, 1]); (a, V), hu = best(P); q.append('%.0f/%.0f/%.0f' % (100 * bx, 100 * a, 100 * hu))
            r.append('%d: %s' % (c, ' two pictures '.join(q)))
        print('%x box / best four corners / hull, percent of the cell' % off); print('    ' + '\n    '.join(r))
