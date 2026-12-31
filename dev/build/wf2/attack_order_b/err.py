"""err.py snap cams seed fix offsets...: how far is the corner of the culling program from the corner of the chip (pixels of 960 x 720), for corners with w > 4 near the picture; and per triangle the error of the
cross product against the margin MG + AD * (|bx|+|by|+|cx|+|cy|). Uses the exact numpy copy of the program (spos.own), so thousands of cameras are possible"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from spos import *
import time, collections
def one(lab, c, K, fix, weapon, mode='n', zoomfar=True):
    a = lab.a; q = msim.Script(); M = lab.move(c['sh'], q); X, Y, W, r = own(a, M, c['rec'], c['org'], K, fix); c379 = fs(c['org'], F32(c['rec'][64:67])); H = ref.chip(a, M, chipmat(c['rec'], weapon), c379, mode); hx, hy, hw = window(H); return X, Y, W, hx, hy, hw, H, M
def tri(a, X, Y, W, hx, hy, hw, lim=4.0, mg=.25, ad=.125):
    """for triangles with three corners in front of lim: cross product of the program, of the chip and the margin"""
    T = a.T; ok = (W[T] > lim).all(1); t = T[ok]; b = lambda P, Q: ((P[t[:, 1]] - P[t[:, 0]]), (Q[t[:, 1]] - Q[t[:, 0]]), (P[t[:, 2]] - P[t[:, 0]]), (Q[t[:, 2]] - Q[t[:, 0]])); bx, by, cx, cy = b(X, Y); c1 = bx * cy - by * cx; m = mg + ad * (abs(bx) + abs(by) + abs(cx) + abs(cy)); hx = np.rint(hx * 4096) / 4096; hy = np.rint(hy * 4096) / 4096; bx, by, cx, cy = b(hx, hy); return ok, c1, bx * cy - by * cx, m
if __name__ == '__main__':
    name, n, seed, fix = ARG[0], int(ARG[1]), int(ARG[2]), int(ARG[3]); lab = Lab(name); K = klass(lab.a); a = lab.a; B = [4, 5, 6, 8, 12, 20, 50, 200, 1000, 1e9]
    for off in [float(x) for x in ARG[4:]]:
        r = np.random.default_rng(seed); C = cams(lab, n, r, [off]); E = {}; wrong = collections.Counter(); use = 0.0
        for c in C:
            for weapon in (False, True):
                X, Y, W, hx, hy, hw, H, M = one(lab, c, K, fix, weapon); ins = (np.abs(hx) < 520) & (np.abs(hy) < 400) & (hw > 4); d = np.maximum(np.abs(X - hx), np.abs(Y - hy)); k = np.digitize(hw, B)
                for j in range(1, len(B)): s = ins & (k == j); E[weapon, j] = max(E.get((weapon, j), 0), d[s].max() if s.any() else 0)
                ok, c1, c2, m = tri(a, X, Y, W, hx, hy, hw); wr = (c1 + m < 0) & (c2 > 0); t = a.T[ok]; vis = (np.abs(hx[t]) < 520).any(1) & (np.abs(hy[t]) < 400).any(1); wrong[weapon] += int((wr & vis).sum()); neg = c2 > 0; use = max(use, float(np.max(np.where(neg & vis, -c1 / m, -9))))
        print(name, 'world offset', off, 'c375 used' if fix else 'as built', '| wrong triangles figure / weapon', wrong[False], wrong[True], '| largest part of the margin used %.3f' % use)
        for weapon in (False, True): print('   ', 'weapon' if weapon else 'figure', 'largest error in pixels for w from', ' '.join('%g: %.4f' % (B[j - 1], E[weapon, j]) for j in range(1, len(B))))
