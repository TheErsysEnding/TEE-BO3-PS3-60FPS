"""boxes.py: the TABLE of the part 'fxtrim' in Python (reference for trim/trimtab.c), and its proof over all effect pictures of the map.
table(off, w, h, five, mips, nx, ny) -> per cell (left, right, top, bottom) in 1/128 of the cell: how much may be cut away BEFORE the margin of 3 screen pixels is taken off again at run time.
A picture level n (0 = finest) is read by the chip as soon as one pixel covers more than half of its texel size (trilinear); then the margin is at least 1.5 * 2^n texels (1.275 taken: 15 percent reserve for the chip's own calculation of the level).
So on every side: table <= E0 - 0.5 texel and table <= E(n) + 1.275 * 2^n, E(n) = part of the cell (in texels of level 0) where the bilinear filter finds nothing but empty texels in level n, neighbour cells included."""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
import numpy as np
from cells import dxt, level
RES = 1.275
def content(m, off, w, h, five, n):
    o, lw, lh = level(off, w, h, five, n); return dxt(m, o, lw, lh, five)[0] > 0
def sides(M, nx, ny, n, w, h):
    """per cell: empty texels (of this level) at left, right, top, bottom of the cell's own content, None = cell completely empty"""
    ch, cw = M.shape[0] // ny, M.shape[1] // nx; r = []
    for k in range(nx * ny):
        ys, xs = np.nonzero(M[(k // nx) * ch:(k // nx + 1) * ch, (k % nx) * cw:(k % nx + 1) * cw]); r.append((xs.min(), cw - 1 - xs.max(), ys.min(), ch - 1 - ys.max()) if len(ys) else None)
    return r, cw, ch
def table(m, off, w, h, five, mips, nx, ny, detail=False):
    """the same whole number arithmetic as trim/trimtab.c"""
    T = [[None] * 4 for _ in range(nx * ny)]; empty = [True] * (nx * ny); why = {}
    for n in range(mips):
        if (w >> n) // nx < 1 or (h >> n) // ny < 1: break
        S, cw, ch = sides(content(m, off, w, h, five, n), nx, ny, n, w, h)
        for k in range(nx * ny):
            x, y = k % nx, k // nx; q = S[k]; nb = (S[y * nx + (x - 1) % nx], S[y * nx + (x + 1) % nx], S[(y - 1) % ny * nx + x], S[(y + 1) % ny * nx + x])
            if n == 0 and q is not None: empty[k] = False
            for i in range(4):
                c = (cw, cw, ch, ch)[i]; touch = nb[i] is not None and nb[i][i ^ 1] == 0; v = 127; e = 0 if q is None else int(q[i])
                if n == 0:
                    if q is not None: v = 0 if touch or e == 0 else (e - 1) * 128 // c
                elif touch or q is not None: v = ((0 if touch or e == 0 else 2 * e - 1) * 500 + 1275) * 16 // (125 * c)
                v = min(v, 127)
                if n == 0 or v < T[k][i]: T[k][i] = v; why[k, i] = -1 - n if touch else n
    R = [None if empty[k] else tuple(T[k]) for k in range(nx * ny)]
    return (R, why) if detail else R
