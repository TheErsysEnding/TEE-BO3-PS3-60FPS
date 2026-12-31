"""cells.py: how much of the cells of the effect pictures is empty (value 0) at all: share of texels, smallest box, smallest octagon (box + 4 cut corners), per mip level"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def dxt(m, off, w, h, five):
    """(alpha, max colour) of the top level as arrays; blocks lie in rows"""
    bs = 16 if five else 8; bw, bh = max(1, (w + 3) // 4), max(1, (h + 3) // 4); b = m.b(0xc0000000 + off, bs * bw * bh)
    if b is None: return None
    B = np.frombuffer(b, np.uint8).reshape(bh, bw, bs); A = np.full((bh * 4, bw * 4), 255, np.uint8)
    if five:
        a0 = B[..., 0].astype(int); a1 = B[..., 1].astype(int); bits = sum(B[..., 2 + i].astype(np.uint64) << np.uint64(8 * i) for i in range(6)); P = np.zeros((bh, bw, 8), int); P[..., 0] = a0; P[..., 1] = a1; g = a0 > a1
        for i in range(1, 7): P[..., 1 + i] = np.where(g, ((7 - i) * a0 + i * a1) // 7, ((5 - i) * a0 + i * a1) // 5 if i < 5 else (0 if i == 5 else 255))
        for t in range(16): A[t // 4::4, t % 4::4] = np.take_along_axis(P, ((bits >> np.uint64(3 * t)) & np.uint64(7)).astype(int)[..., None], 2)[..., 0]
    c = B[..., 8:] if five else B; c0 = c[..., 0].astype(int) | c[..., 1].astype(int) << 8; c1 = c[..., 2].astype(int) | c[..., 3].astype(int) << 8; ix = sum(c[..., 4 + i].astype(np.uint32) << np.uint32(8 * i) for i in range(4))
    def rgb(v): return np.stack([(v >> 11 & 31) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31], -1)
    r0, r1 = rgb(c0), rgb(c1); g = (c0 > c1) | bool(five); Q = np.zeros((bh, bw, 4, 3), int); Q[:, :, 0] = r0; Q[:, :, 1] = r1; Q[:, :, 2] = np.where(g[..., None], (2 * r0 + r1) // 3, (r0 + r1) // 2); Q[:, :, 3] = np.where(g[..., None], (r0 + 2 * r1) // 3, 0); C = np.zeros((bh * 4, bw * 4, 3), np.uint8)
    for t in range(16): C[t // 4::4, t % 4::4] = np.take_along_axis(Q, ((ix >> np.uint32(2 * t)) & np.uint32(3)).astype(int)[..., None, None].repeat(3, 3), 2)[:, :, 0]
    if not five:
        for t in range(16): A[t // 4::4, t % 4::4] = np.where(~g & (((ix >> np.uint32(2 * t)) & np.uint32(3)) == 3), 0, 255)
    return A[:h, :w], C[:h, :w]
def level(off, w, h, five, l):
    for i in range(l): off += (16 if five else 8) * max(1, (w + 3) // 4) * max(1, (h + 3) // 4); w = max(1, w // 2); h = max(1, h // 2)
    return off, w, h
def shape(M):
    """M: texel > 0; share, box share, octagon share (box with the 4 corners cut at 45 degrees in units of the box)"""
    H, W = M.shape; ys, xs = np.nonzero(M)
    if not len(ys): return 0, 0, 0, None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; bx = (x1 - x0) * (y1 - y0); u = (xs - x0) / (x1 - x0); v = (ys - y0) / (y1 - y0); du, dv = 1 / (x1 - x0), 1 / (y1 - y0); cut = 0
    for a, b in ((u, v), (1 - u - du, v), (u, 1 - v - dv), (1 - u - du, 1 - v - dv)): cut += max(0, (a + b).min()) ** 2 / 2
    return M.mean(), bx / (W * H), bx * (1 - cut) / (W * H), (x0, y0, x1, y1)
if __name__ == '__main__':
    m = Mem('frame3')
    for off, w, h, five, cx, cy, pix in ((0x430c700, 512, 256, 1, 4, 2, 1946), (0x31a9680, 256, 256, 0, 4, 1, 826), (0x317eb80, 512, 512, 0, 2, 2, 362), (0x313c000, 512, 256, 0, 4, 2, 261), (0x38c0680, 64, 64, 1, 1, 1, 304), (0x2fac380, 64, 64, 1, 1, 1, 424), (0x317c080, 128, 64, 1, 4, 2, 18), (0x3f59580, 256, 256, 1, 4, 4, 20)):
        A, C = dxt(m, off, w, h, five); print('== %x %dx%d %s  %dk shaded pixels; alpha 0..%d mean %.1f, colour channels max %s mean %s' % (off, w, h, 'DXT5' if five else 'DXT1', pix, A.max(), A.mean(), C.reshape(-1, 3).max(0), C.reshape(-1, 3).mean(0).round(1)))
        for l in range(3):
            o, lw, lh = level(off, w, h, five, l); A, C = dxt(m, o, lw, lh, five); X = A if five else C[..., 0]; r = []
            for j in range(cy):
                for i in range(cx): s = shape(X[j * lh // cy:(j + 1) * lh // cy, i * lw // cx:(i + 1) * lw // cx] > 0); r.append('%.0f/%.0f/%.0f' % (100 * s[0], 100 * s[1], 100 * s[2]))
            print('   level %d, percent of the cell > 0 / box / octagon:' % l, ' '.join(r))
