from pm import *
m = M('frame1', None); D = m.arr(0xc0ca0000, 720 * 1024, '>f4').reshape(720, 1024)[:, :960].astype(np.float32); Z = m.arr(0xc1260000, 720 * 1280, '>u4').reshape(720, 1280)[:, :960].astype(np.uint32)
z = Z >> 8; e = (z >> 16).astype(np.int64); man = (z & 0xffff).astype(np.float64); V = np.ldexp(1 + man / 65536, e - 127)
print('exponents', np.unique(e)[[0, 1, -2, -1]], 'depth copy > 1:', (D > 1).mean(), 'zbuffer > 1:', (V > 1).mean(), 'zero', (z == 0).mean())
for y, x in ((576, 640), (720 - 145, 640), (600, 700)): print('%08x' % Z[y, x], V[y, x], D[y, x])
ok = V <= 1; print('for <= 1: largest difference', np.abs(V - D)[ok].max(), 'relative', (np.abs(V - D)[ok] / np.maximum(V[ok], 1e-30)).max()); q = ~ok; print('for > 1', V[q][:5], D[q][:5], np.abs(V - D)[q].max())
print('buffer rows of clear', np.unique(Z >> 24, return_counts=True)[0][-5:])
