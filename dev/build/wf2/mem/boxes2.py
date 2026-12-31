"""boxes2.py: the TABLE of the part 'trimtab', second form, in Python (reference for trim2/trimtab.c), written on its own: 8 entries (left, right, top, bottom in 1/128 of the cell) per picture and grid.
Alpha is taken as an exact fraction (in 1/35 of a step): a texel counts at level l when alpha > LIM[l]."""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
import numpy as np
from cells import level
LIM = (0, 1, 2, 4, 8, 18, 42, 127)
def alpha35(m, off, w, h, five):
    """alpha of every texel times 35"""
    bs = 16 if five else 8; bw, bh = max(1, (w + 3) // 4), max(1, (h + 3) // 4); B = np.frombuffer(m.b(0xc0000000 + off, bs * bw * bh), np.uint8).reshape(bh, bw, bs).astype(np.int64); A = np.zeros((bh * 4, bw * 4), np.int64)
    if five:
        a0, a1 = B[..., 0], B[..., 1]; P = np.zeros((bh, bw, 8), np.int64); g = a0 > a1; P[..., 0] = 35 * a0; P[..., 1] = 35 * a1
        for i in range(1, 7): P[..., 1 + i] = np.where(g, 5 * ((7 - i) * a0 + i * a1), 7 * ((5 - i) * a0 + i * a1) if i < 5 else (0 if i == 5 else 35 * 255))
        bits = sum(B[..., 2 + i] << (8 * i) for i in range(6)); val = lambda t: np.take_along_axis(P, (bits >> (3 * t) & 7)[..., None], 2)[..., 0]
    else:
        c0 = B[..., 0] | B[..., 1] << 8; c1 = B[..., 2] | B[..., 3] << 8; ix = sum(B[..., 4 + i] << (8 * i) for i in range(4)); val = lambda t: np.where((c0 <= c1) & ((ix >> (2 * t) & 3) == 3), 0, 35 * 255)
    for t in range(16): A[t // 4::4, t % 4::4] = val(t)
    return A[:h, :w]
def table2(m, off, w, h, five, mips, nx, ny):
    n = nx * ny; L = 8 // n if n < 8 else 1; A = []
    for q in range(mips):
        if (w >> q) // nx < 1 or (h >> q) // ny < 1: break
        o, lw, lh = level(off, w, h, five, q); A.append(alpha35(m, o, lw, lh, five))
    E = [[127] * 4 for _ in range(8)]; sh = max(0, n.bit_length() - 4)
    for l in range(L):
        S = []
        for a in A:
            ch, cw = a.shape[0] // ny, a.shape[1] // nx; r = []
            for k in range(n):
                ys, xs = np.nonzero(a[(k // nx) * ch:(k // nx + 1) * ch, (k % nx) * cw:(k % nx + 1) * cw] > 35 * LIM[l]); r.append((int(xs.min()), cw - 1 - int(xs.max()), int(ys.min()), ch - 1 - int(ys.max())) if len(ys) else None)
            S.append((r, cw, ch))
        for k in range(n):
            x, y = k % nx, k // nx; T = [127] * 4
            for q, (r, cw, ch) in enumerate(S):
                nb = (r[y * nx + (x - 1) % nx], r[y * nx + (x + 1) % nx], r[(y - 1) % ny * nx + x], r[(y + 1) % ny * nx + x])
                for i in range(4):
                    c = (cw, cw, ch, ch)[i]; touch = nb[i] is not None and nb[i][i ^ 1] == 0; e = r[k][i] if r[k] else None
                    if touch or e == 0: v = 0 if q == 0 else 1275 * 16 // (125 * c)
                    elif e is None: v = 127
                    else: v = (e - 1) * 128 // c if q == 0 else ((2 * e - 1) * 500 + 1275) * 16 // (125 * c)
                    T[i] = min(T[i], v)
            if S[0][0][k] is None: T = [min(63, v) for v in T]
            j = k * L + l if n <= 8 else k >> sh; E[j] = [min(p, q) for p, q in zip(E[j], T)]
    return [tuple(e) for e in E], sh, L
