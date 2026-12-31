"""the pixels of the in-game HUD (command list of the snapshot, textures out of the recording frame2): how many have alpha 0 (blending changes nothing there)"""
import sys; A0 = sys.argv[1:] or ['fire', '3000ce8c']; sys.argv = ['x'] + A0
from hud2 import *
import pm, collections
f2 = pm.M('frame2', None); TC = {}
def b565(c): r, g, b = c >> 11, c >> 5 & 63, c & 31; return np.stack([(r << 3 | r >> 2), (g << 2 | g >> 4), (b << 3 | b >> 2)], -1).astype(np.int32)
def texture(o, f, w, h, pitch, chip=True):
    k = (o, f, w, h)
    if k in TC: return TC[k]
    ty = f & 0x1f; lin = f >> 5 & 1
    if ty in (6, 7, 8):
        bs = 8 if ty == 6 else 16; bw, bh = (w + 3) // 4, (h + 3) // 4; p = pitch if lin else bw * bs; raw = np.stack([f2.arr(0xc0000000 + o + p * y, bw * bs, 'u1') for y in range(bh)]).reshape(bh, bw, bs); c = raw[..., bs - 8:]; c0 = c[..., 0].astype(np.uint32) | c[..., 1].astype(np.uint32) << 8; c1 = c[..., 2].astype(np.uint32) | c[..., 3].astype(np.uint32) << 8; ix = sum(c[..., 4 + i].astype(np.uint32) << 8 * i for i in range(4))
        a, b = b565(c0), b565(c1); four = (c0 > c1) | (ty != 6); f4 = four[..., None]; P = np.stack([a, b, np.where(f4, (2 * a + b) // 3, (a + b) // 2), np.where(f4, (a + 2 * b) // 3, 0)], 2); al = np.full(P.shape[:3], 255); al[..., 3] = np.where(four, 255, 0)
        out = np.zeros((bh * 4, bw * 4, 4), np.float32)
        if ty == 7: av = sum(raw[..., i].astype(np.uint64) << np.uint64(8 * i) for i in range(8))
        for y in range(4):
            for x in range(4):
                s = (ix >> 2 * (4 * y + x) & 3).astype(int); out[y::4, x::4, :3] = np.take_along_axis(P, s[..., None, None], 2)[:, :, 0]; out[y::4, x::4, 3] = ((av >> np.uint64(4 * (4 * y + x))) & np.uint64(15)).astype(np.float32) * 17 if ty == 7 else np.take_along_axis(al, s[..., None], 2)[..., 0]
        out = out[:h, :w] / 255
    elif ty == 5:
        if not lin and w * h > 1: raise SystemExit('swizzled argb')
        p = pitch if lin else 4 * w; r = np.stack([f2.arr(0xc0000000 + o + p * y, 4 * w, 'u1') for y in range(h)]).reshape(h, w, 4); out = r[..., [1, 2, 3, 0]].astype(np.float32) / 255
    TC[k] = out; return out
def sample(T, u, v):
    h, w = T.shape[:2]; x, y = u * w - .5, v * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx_, fy = (x - x0)[..., None], (y - y0)[..., None]; g = lambda X, Y: T[np.clip(Y, 0, h - 1), np.clip(X, 0, w - 1)]
    return (g(x0, y0) * (1 - fx_) + g(x0 + 1, y0) * fx_) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx_) + g(x0 + 1, y0 + 1) * fx_) * fy
def quad(P, w, uv, col):
    """pixels of a quad (two triangles 0 1 2, 0 2 3): x, y, u, v, colour, perspective-true"""
    out = []
    for t in ((0, 1, 2), (0, 2, 3)):
        p = P[list(t)]; x0, y0 = np.maximum(np.floor(p.min(0)), 0).astype(int); x1, y1 = np.minimum(np.ceil(p.max(0)), (1280, 1080)).astype(int)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-9: continue
        b1 = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (Y - p[0, 1])) / d; b2 = ((p[1, 0] - p[0, 0]) * (Y - p[0, 1]) - (X - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; b0 = 1 - b1 - b2; e = 1e-7; k = (b0 >= -e) & (b1 >= -e) & (b2 > e if t[1] == 2 else b2 >= -e)
        if t == (0, 2, 3): k &= b1 > -e
        B = np.stack([b0[k], b1[k], b2[k]], 1) / w[list(t)]; B /= B.sum(1, keepdims=True); out.append((X[k], Y[k], B @ uv[list(t)], B @ col[list(t)]))
    return out
if __name__ == '__main__':
    tot = z = 0; n = 0; hist = np.zeros(6, int); byb = collections.Counter(); cov = np.zeros((1080, 1280), np.uint8); im = None
    for a, k, G, x in D:
        if k != 'DRAW': continue
        n += 1
        if G.get(0x210) not in (0x2900000, 0x23b0000) or not G.get(0x1744 + 8, 0) & 0xf0 or G.get(0x324) == 0: continue
        I, A = verts(m, G, x); P, w = corners(G, x, I, A); T = texture(G[0x1a00], G[0x1a04] >> 8 & 255, G[0x1a18] >> 16, G[0x1a18] & 0xffff, G.get(0x1840, 0) & 0xfffff); fp = G[0x8e4] & ~3; bl = (G[0x314], G[0x318]); dn = dz = dl = 0; NB = 0
        for q in range(0, len(P) - 3, 4):
            for X, Y, uv, col in quad(P[q:q + 4], w[q:q + 4], A[8][q:q + 4], A[3][q:q + 4]):
                t = sample(T, uv[:, 0], uv[:, 1]); al = t[:, 3] * col[:, 3]; rgb = t[:, :3] * col[:, :3]
                a8 = np.floor(al * 255 + .5).astype(int); none = a8 == 0
                if bl == (0x3020302, 0x10001): nb = none | (np.floor(rgb.max(1) * al * 255 + .5) == 0)
                else: nb = none
                dn += len(X); dz += int(none.sum()); dl += int(nb.sum()); byy = Y.astype(int); bx = X.astype(int); np.add.at(cov, (byy, bx), 1)
        tot += dn; z += dz; byb[('%x' % fp, '%x/%x' % bl)] += dn; NB += dl
        print('%2d %-22s FP %x bl %x/%x  pixels %7d  alpha 0: %7d (%3d %%)  no change %7d' % (n, tex(G, 0), fp, *bl, dn, dz, 100 * dz // max(dn, 1), dl))
    print('all', tot, 'alpha 0', z, '%.1f %%' % (100 * z / tot), dict(byb)); print('pixels touched at least once', int((cov > 0).sum()), 'layers max', cov.max())
