"""are two pictures of the frozen scene equal? compares the two output buffers of frame1; statistics of the edge smoothing per block"""
from pm import *
m = M('frame1', None); g = lambda o, w, h, p: m.arr(0xc0000000 + o, h * p // 4, '>u4').reshape(h, p // 4)[:, :w].astype(np.uint32)
ch = lambda a: np.stack([a >> 16 & 255, a >> 8 & 255, a & 255, a >> 24], 2).astype(np.int32)
a, b = ch(g(0x2900000, 1280, 1080, 0x1400)), ch(g(0x23b0000, 1280, 1080, 0x1400)); d = np.abs(a - b).max(2); print('fb0/fb1 different', (d > 0).sum(), 'max', d.max()); y, x = np.nonzero(d); print('rows', y.min() if len(y) else None, y.max() if len(y) else None, 'cols', x.min() if len(x) else None, x.max() if len(x) else None)
H, _, _ = np.histogram2d(y, x, bins=[12, 16], range=[[0, 1080], [0, 1280]]); print(H.astype(int))
s, t = ch(g(0x9c0000, 960, 720, 0x1000)), ch(g(0xf80000, 960, 720, 0x1000)); c = (np.abs(s - t).max(2) > 0)
for n in (2, 4, 8, 16, 32): q = c.reshape(720 // n, n, 960 // n, n).any((1, 3)) if 720 % n == 0 else None; print('blocks of', n, 'with a changed pixel', None if q is None else q.mean())
L = s[:, :, 3].astype(np.float32); e = np.pad(L, 1, mode='edge'); cor = lambda dy, dx: (e[1 + dy:721 + dy, 1 + dx:961 + dx] + e[1:721, 1 + dx:961 + dx] + e[1 + dy:721 + dy, 1:961] + e[1:721, 1:961]) / 4
C = [cor(-1, -1), cor(-1, 1), cor(1, -1), cor(1, 1), L]; mx = np.max(C, 0); mn = np.min(C, 0); need = ~(4 * (mx - mn) < mx); print('pixels that fail the skip test', need.mean(), 'changed but skipped', (c & ~need).mean(), 'not skipped but unchanged', (need & ~c).mean())
for n in (2, 4, 8, 16): print('blocks', n, 'with a pixel that needs work', need.reshape(720 // n, n, 960 // n, n).any((1, 3)).mean())
