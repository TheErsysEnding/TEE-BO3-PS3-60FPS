"""glow8.py [rec]: the glow (160x90, half float, 64c000) kept in two 8 bit pictures (high and low part, filtered by the chip one by one, then added): how many pixels of the colour correction change by how much?
Colour correction calculated for the whole picture from the scene of the simulator (frame1), glow and colour cube of the recording"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys; A = sys.argv[1:]; sys.argv = ['x']
from pm import *
rec = A[0] if A else 'frame1'; m = M(rec, None); H = lambda x: x.astype(np.float16).astype(np.float32)
S = np.fromfile('@BO3@/build/wf2/post/sim/scene_f80000.raw', '>u4').astype(np.uint32).reshape(720, 1024)[:, :960]; b0 = m.rd(0xc0000000 + 0x9c0000, 64); print('scene words', ['%08x' % x for x in S[300, 300:304]])
g = np.frombuffer(m.rd(0xc0000000 + 0x64c000, 90 * 0xa00), '>f2').reshape(90, 0xa00 // 8, 4)[:, :160].astype(np.float32); print('glow: channels max', g.max((0, 1)), 'mean', g.mean((0, 1)), 'min', g.min((0, 1)))
cu = np.frombuffer(m.rd(0xc0000000 + 0x2e50000, 32 * 1024 * 4), '>u4').reshape(32, 32, 32); cub = np.stack([(cu >> s & 255) for s in (16, 8, 0)], -1).astype(np.float32) / 255
def srgb(u): c = u.astype(np.float32) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
s = np.stack([srgb(S >> k & 255) for k in (16, 8, 0)], -1)
def bil(t, w, h):
    """bilinear reading at the centres of the 960x720 pixels, edge = last texel; weights with 8 bits as in the chip"""
    u = (np.arange(960) + .5) / 960 * w - .5; v = (np.arange(720) + .5) / 720 * h - .5; x0 = np.floor(u).astype(int); y0 = np.floor(v).astype(int); q = lambda f: (np.floor(f * 256) / 256).astype(np.float32); fx, fy = q(u - x0)[None, :, None], q(v - y0)[:, None, None]
    c = lambda i, n: np.clip(i, 0, n - 1); p = lambda j, i: t[c(j, h)][:, c(i, w)]; return (p(y0, x0) * (1 - fx) + p(y0, x0 + 1) * fx) * (1 - fy) + (p(y0 + 1, x0) * (1 - fx) + p(y0 + 1, x0 + 1) * fx) * fy
def tri(c):
    """colour cube, three-way linear; c = coordinates 0..1 (red = x, green = y, blue = z)"""
    q = c * 32 - .5; i = np.floor(q).astype(int); f = np.floor((q - i) * 256) / 256; f = f.astype(np.float32); o = 0; cl = lambda x: np.clip(x, 0, 31)
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1): w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if d else 1 - f[..., 2]); o = o + w[..., None] * cub[cl(i[..., 2] + d), cl(i[..., 1] + b), cl(i[..., 0] + a)]
    return o
def cc(add):
    """add(C) -> C with the glow, C = 4 * scene in half"""
    c = add(H(s)); c = H(c * np.float32(-1.2998046875)); e = H(np.exp2(c)); w = np.clip(H(1 - e), 0, 1); r = H(np.sqrt(w)); r = H(r * np.float32(.96875) + np.float32(.015625)); o = H(tri(r)); l = H(o @ np.array([.299, .587, .114], np.float32))
    return np.floor(np.clip(np.concatenate([o, l[..., None]], -1), 0, 1) * 255 + .5).astype(np.int16)
G = H(bil(g[..., :3], 160, 90)); old = cc(lambda x: H(x * 4 + G))
R = np.frombuffer(m.rd(0xc0000000 + 0x9c0000, 720 * 4096), '>u4').reshape(720, 1024)[:, :960]; real = np.stack([(R >> k & 255) for k in (16, 8, 0, 24)], -1).astype(np.int16); d = np.abs(old - real); print('my calculation against the recorded result 9c0000: pixels different %d, more than 1: %d, largest %d' % ((d.max(-1) > 0).sum(), (d.max(-1) > 1).sum(), d.max()))
def rep(n, new): d = np.abs(new - old).max(-1); print('%-46s changed pixels %6d (%.2f %%), by more than 1: %d, by more than 2: %d, largest %d' % (n, (d > 0).sum(), (d > 0).mean() * 100, (d > 1).sum(), (d > 2).sum(), d.max()))
for SC in (1., 2., 4.):
    q = np.clip(g[..., :3] / SC, 0, 1); q16 = np.floor(q * 65025 + .5); hi = np.floor(q16 / 255); lo = q16 - 255 * hi; hi, lo = (hi / 255).astype(np.float32), (lo / 255).astype(np.float32); hb, lb = H(bil(hi, 160, 90)), H(bil(lo, 160, 90))
    rep('high + low, scale %g' % SC, cc(lambda x: H(H(x * 4 + hb * np.float32(SC)) + lb * np.float32(SC / 255)))); rep('high + low, low first', cc(lambda x: H(x * 4 + H(hb * np.float32(SC) + lb * np.float32(SC / 255)))))
    y = np.floor(q * 65535 + .5).astype(np.float32) / 65535; yb = H(bil(y, 160, 90)); rep('16 bit fixed (Y16X16), scale %g' % SC, cc(lambda x: H(x * 4 + H(yb * np.float32(SC)))))
    e = np.floor(q * 255 + .5).astype(np.float32) / 255; rep('only 8 bit, scale %g' % SC, cc(lambda x: H(x * 4 + H(bil(e, 160, 90)) * np.float32(SC))))
rep('16F without half rounding of the glow', cc(lambda x: H(x * 4 + bil(g[..., :3], 160, 90))))
