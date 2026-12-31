"""ras.py: small depth-only rasterizer (numba) for the shadow maps: depth, number of the winning draw per texel, counters per draw"""
import numpy as np, numba as nb
@nb.njit(cache=True, fastmath=False)
def tris(X, Y, Z, T, Zb, Id, no, W, H, cull, pf, pu, cnt, tid, tbase, lo, hi):
    """X, Y, Z = window positions of the vertices (Z = depth without offset), T = triples; cull 1 = back faces away (front = clockwise on the screen, proved with floors below the camera in wind2.py); cnt: 0 triangles, 1 culled, 2 without texel, 3 texels inside, 4 texels that passed the test when drawn"""
    for t in range(T.shape[0]):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]; cnt[0] += 1
        x0, y0, x1, y1, x2, y2 = X[a], Y[a], X[b], Y[b], X[c], Y[c]
        x0 = np.floor(x0 * 16 + .5) / 16; y0 = np.floor(y0 * 16 + .5) / 16; x1 = np.floor(x1 * 16 + .5) / 16; y1 = np.floor(y1 * 16 + .5) / 16; x2 = np.floor(x2 * 16 + .5) / 16; y2 = np.floor(y2 * 16 + .5) / 16
        ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if ar == 0: cnt[1] += 1; continue
        if cull and ar < 0: cnt[1] += 1; continue
        z0, z1, z2 = Z[a], Z[b], Z[c]; dzx = ((z1 - z0) * (y2 - y0) - (z2 - z0) * (y1 - y0)) / ar; dzy = ((z2 - z0) * (x1 - x0) - (z1 - z0) * (x2 - x0)) / ar
        off = pf * max(abs(dzx), abs(dzy)) + pu / 16777216.
        if ar < 0: x1, x2, y1, y2 = x2, x1, y2, y1
        mx, my, Mx, My = min(x0, x1, x2), min(y0, y1, y2), max(x0, x1, x2), max(y0, y1, y2)
        ix0 = max(int(np.ceil(mx - .5)), 0); iy0 = max(int(np.ceil(my - .5)), 0); ix1 = min(int(np.floor(Mx - .5)), W - 1); iy1 = min(int(np.floor(My - .5)), H - 1)
        n = 0
        A0, B0 = -(y1 - y0), x1 - x0; A1, B1 = -(y2 - y1), x2 - x1; A2, B2 = -(y0 - y2), x0 - x2
        t0 = A0 > 0 or (A0 == 0 and B0 > 0); t1 = A1 > 0 or (A1 == 0 and B1 > 0); t2 = A2 > 0 or (A2 == 0 and B2 > 0)
        for y in range(iy0, iy1 + 1):
            py = y + .5
            for x in range(ix0, ix1 + 1):
                px = x + .5; e0 = A0 * (px - x0) + B0 * (py - y0)
                if e0 < 0 or (e0 == 0 and not t0): continue
                e1 = A1 * (px - x1) + B1 * (py - y1)
                if e1 < 0 or (e1 == 0 and not t1): continue
                e2 = A2 * (px - x2) + B2 * (py - y2)
                if e2 < 0 or (e2 == 0 and not t2): continue
                z = z0 + dzx * (px - X[a]) + dzy * (py - Y[a]) + off; n += 1
                if z < lo or z > abs(hi):                     # hi negative: pixels in front of the near plane are thrown away, else clamped
                    if z >= lo and hi > 0: z = hi
                    else: continue
                if z > Zb[y, x]:
                    Zb[y, x] = z; Id[y, x] = no; tid[y, x] = tbase + t; cnt[4] += 1
        if n == 0: cnt[2] += 1
        cnt[3] += n
