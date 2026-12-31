"""twin.py: all level surfaces of the map in the snapshot r20: which small ones (up to 4 triangles) lie completely ON another surface (same plane, same side)?
For those the counter of the game can be 0 although nothing is in front of them; part B draws them always, so what is seen there may change."""
import sys, struct, collections, numpy as np, numba as nb; sys.dont_write_bytecode = True; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf2/attack_cond'); import chk
from chk import *
snap('r20')
def rd(ad, n):
    for b, l, o in V_.REG:
        if b <= ad < b + l: return np.array(V_.mm[o + ad - b:o + ad - b + n])
TAB, POS, IDX = 0x34c74410, 0x30000000 + 0x4117880, 0x30000000 + 0x46deea0
t = rd(TAB, 96 * 60000).view('>u4').reshape(-1, 24).astype(np.int64); n = 0
while n < len(t) and 0x1300000 <= t[n, 16] < 0x1500000 and 0 <= (t[n, 14] & 0xffff) < 0x4000: n += 1
t = t[:n]; tri = (t[:, 14] & 0xffff).astype(int); first = t[:, 15]; voff = t[:, 7]; mat = t[:, 16]
fl = lambda a: np.frombuffer(np.asarray(a).astype('>u4').tobytes(), '>f4').astype(np.float64)
O = fl(t[:, 0:4].ravel()).reshape(-1, 4); B0 = fl(t[:, 4:7].ravel()).reshape(-1, 3); B1 = fl(t[:, 8:11].ravel()).reshape(-1, 3)
R3 = next((b, l, o) for b, l, o in V_.REG if b == 0x30000000); M3 = V_.mm[R3[2]:R3[2] + R3[1]]
T = []; S = []; wrong = 0; empty = 0
for k in range(n):
    if not tri[k]: empty += 1; continue
    a = IDX - 0x30000000 + 2 * int(first[k])
    if a + 6 * tri[k] > len(M3): wrong += 1; continue
    q = np.array(M3[a:a + 6 * tri[k]]).view('>u2').astype(np.int64); v = POS - 0x30000000 + int(voff[k]); big = t[k, 3] == 0x3f800000 and not t[k, :3].any(); st = 16 if big else 8; e = v + st * (int(q.max()) + 1)
    if e > len(M3): wrong += 1; tri[k] = 0; continue
    p = (np.array(M3[v:e]).view('>f4').reshape(-1, 4)[:, :3].astype(np.float64)[q] if big else np.array(M3[v:e]).view('>i2').reshape(-1, 4)[:, :3].astype(np.float64)[q] * O[k, 3] + O[k, :3]).reshape(-1, 3, 3)
    if not np.isfinite(p).all() or (p.reshape(-1, 3).min(0) < B0[k] - 1).any() or (p.reshape(-1, 3).max(0) > B1[k] + 1).any(): wrong += 1; tri[k] = 0; continue
    T.append(p); S += [k] * tri[k]
print('table entries', n, 'without triangles', empty, 'positions outside of the box of the entry (left out)', wrong, '; good surfaces', int((tri > 0).sum()), 'triangles', int(tri.sum()), ', with up to 4 triangles', int(((tri > 0) & (tri <= 4)).sum()))
T = np.concatenate(T); S = np.array(S); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); ok = A > 1e-3; T, S, N, A = T[ok], S[ok], N[ok] / A[ok][:, None], A[ok]; D = (N * T[:, 0]).sum(1); print('triangles with area', len(T))
W = np.array([[1/3, 1/3, 1/3], [.8, .1, .1], [.1, .8, .1], [.1, .1, .8], [.45, .45, .1], [.45, .1, .45], [.1, .45, .45], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]])
@nb.njit(cache=False)
def cover(T, S, N, D, W, small, eps):
    """for every triangle of a small surface: which of the 10 points lie in a triangle of another surface in the same plane; gives the best partner and how many points are covered at all"""
    m = len(T); C = np.zeros((m, 10), np.int32) - 1
    for i in range(m):
        if not small[S[i]]: continue
        lo = np.array([min(T[i, 0, a], T[i, 1, a], T[i, 2, a]) for a in range(3)]); hi = np.array([max(T[i, 0, a], T[i, 1, a], T[i, 2, a]) for a in range(3)])
        for j in range(m):
            if S[j] == S[i]: continue
            c = N[i, 0] * N[j, 0] + N[i, 1] * N[j, 1] + N[i, 2] * N[j, 2]
            if c < 0.99999: continue
            bad = False
            for a in range(3):
                if min(T[j, 0, a], T[j, 1, a], T[j, 2, a]) > hi[a] + eps or max(T[j, 0, a], T[j, 1, a], T[j, 2, a]) < lo[a] - eps: bad = True; break
            if bad: continue
            for w in range(10):
                p = np.zeros(3)
                for a in range(3): p[a] = W[w, 0] * T[i, 0, a] + W[w, 1] * T[i, 1, a] + W[w, 2] * T[i, 2, a]
                if abs(N[j, 0] * p[0] + N[j, 1] * p[1] + N[j, 2] * p[2] - D[j]) > eps: continue
                ins = True
                for e in range(3):
                    f = (e + 1) % 3; ex = T[j, f] - T[j, e]; q = p - T[j, e]
                    v = (ex[1] * q[2] - ex[2] * q[1]) * N[j, 0] + (ex[2] * q[0] - ex[0] * q[2]) * N[j, 1] + (ex[0] * q[1] - ex[1] * q[0]) * N[j, 2]
                    if v < -1e-6: ins = False; break
                if ins: C[i, w] = S[j]
    return C
if __name__ == '__main__':
    small = (tri > 0) & (tri <= 4)
    for eps in (0.002, 0.05):
        C = cover(T, S, N, D, W, small, eps); full = collections.defaultdict(list)
        for i in np.nonzero(small[S])[0]: full[S[i]].append(C[i])
        F = {k: np.concatenate(v) for k, v in full.items()}; whole = {k: collections.Counter(v.tolist()).most_common(1)[0][0] for k, v in F.items() if (v >= 0).all()}; part = [k for k, v in F.items() if (v >= 0).any() and k not in whole]
        ar = np.zeros(n); np.add.at(ar, S, A / 2)
        print('distance up to %g: small surfaces completely on another one %d (%.2f %% of all small ones), partly %d; with another material %d; area of the completely covered ones %.0f of %.0f (all small ones)' % (eps, len(whole), 100 * len(whole) / small.sum(), len(part), sum(1 for k, j in whole.items() if mat[k] != mat[j]), sum(ar[k] for k in whole), ar[small].sum()))
        print('   (surface, partner, triangles, area, same material, order in the table):', [(k, j, int(tri[k]), round(float(ar[k])), bool(mat[k] == mat[j])) for k, j in sorted(whole.items())][:40])
    np.save('out/twin_whole.npy', np.array(sorted(whole.items())))
