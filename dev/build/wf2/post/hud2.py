"""in-game HUD: pixel area of every draw on the output picture, colours, invisible parts, repeated draws"""
import sys
from hud1 import *
def corners(G, x, I, A):
    C = x['C']; c = lambda n: np.array([f(C.get(n * 4 + q, 0)) for q in range(4)]); P = A[0]; P = np.hstack([P, np.zeros((len(P), 4 - P.shape[1]))]) if P.shape[1] < 4 else P; P = P.copy(); P[:, 3] = 1; W = P @ np.array([c(376), c(377), c(378), c(379)]); H = W @ np.array([c(372), c(373), c(374), c(375)])
    vw, vh = 1280, 1080; vp = [f(G.get(0xa20 + 4 * q, 0)) for q in range(8)]; w = H[:, 3]; return np.stack([H[:, 0] / w * vp[4] + vp[0], H[:, 1] / w * vp[5] + vp[1]], 1), w
def area(q):
    """visible area of a polygon on 1280x1080 (clipped)"""
    p = [tuple(v) for v in q]
    for ax, lim, s in ((0, 0, 1), (0, 1280, -1), (1, 0, 1), (1, 1080, -1)):
        o = []
        for a, b in zip(p, p[1:] + p[:1]):
            da, db = s * (a[ax] - lim), s * (b[ax] - lim)
            if da >= 0: o.append(a)
            if (da >= 0) != (db >= 0): t = da / (da - db); o.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        p = o
        if not p: return 0.
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
def table(m, D, targets=(0x2900000, 0x23b0000)):
    R = []; n = 0
    for a, k, G, x in D:
        if k != 'DRAW': continue
        n += 1
        if G.get(0x210) not in targets or not G.get(0x1744 + 8, 0) & 0xf0: continue
        I, A = verts(m, G, x)
        if A.get(0) is None: R.append((n, a, None)); continue
        P, w = corners(G, x, I, A); q = [P[i:i + 4] for i in range(0, len(P) - 3, 4)]; ar = [area(z) for z in q]; co = A.get(3); al = [float(co[i:i + 4, 3].max()) for i in range(0, len(P) - 3, 4)] if co is not None else [1.] * len(q); rgb = [co[i:i + 4, :3].max() for i in range(0, len(P) - 3, 4)] if co is not None else [1.] * len(q)
        R.append((n, a, dict(area=sum(ar), ar=ar, al=al, rgb=rgb, box=(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()), tex=tex(G, 0), fp=G[0x8e4], bl=(G.get(0x314, 0), G.get(0x318, 0)), M=G.get(0x324, 0), key=(str(np.round(P, 2).tolist()), str(np.round(A[8], 4).tolist()) if A.get(8) is not None else '', G[0x8e4], tex(G, 0)), col=co[0].round(3).tolist() if co is not None else None, st=(G.get(0x328, 0), G.get(0x340, 0), G.get(0x348, 0), G.get(0x34c, 0), G.get(0x350, 0)), zt=G.get(0xa74, 0))))
    return R
if __name__ == '__main__':
    R = table(m, D); tot = 0; seen = {}
    for n, a, r in R:
        if r is None: print(n, '%x no data' % a); continue
        inv = sum(x for x, al in zip(r['ar'], r['al']) if al < 1 / 510); tot += r['area']; dup = seen.get(r['key']); seen.setdefault(r['key'], n)
        print('%2d %x %8.0f px  box %5.0f,%5.0f..%5.0f,%5.0f  quads %d  colour %s  %s  FP %x  bl %x/%x M %x st %s%s%s' % (n, a, r['area'], *r['box'], len(r['ar']), r['col'], r['tex'], r['fp'], *r['bl'], r['M'], ' '.join('%x' % z for z in r['st']), '   INVISIBLE %.0f' % inv if inv else '', '   SAME AS %d' % dup if dup else ''))
    print('together %.0f pixels = %.2f pictures of 1280x1080' % (tot, tot / 1382400))
