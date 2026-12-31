"""test.py [rounds]: old 966828 against bx_v with made-up numbers: ranges of the game, borders (equal, one step beside, +-1e-5, +-2^-16), special numbers"""
import sys, time; sys.path.insert(0, '@BO3@/build/wf1/r2_waitscene'); import numpy as np
A = sys.argv[1:]; sys.argv = ['x']; from pic import *
N = 20000; m = pic('fire', nuge=0); D = H + 'box/'; sym = {'bx_v': 0xd84d00, 'tst': 0xd84e00}; m.map(0xd84d00, 0x300); m.write(0xd84d00, open(D + 'box.bin', 'rb').read()); m.write(0xd84e00, open(D + 'boxtest.bin', 'rb').read())
C, R = 0x50000000, 0x50800000; m.map(C, 80 * N + 65536); m.map(R, 8 * N + 65536)
rng = np.random.default_rng(int(A[1]) if len(A) > 1 else 1); SP = np.array([0, -0.0, 1e-5, -1e-5, 9.999999747e-6, -9.999999747e-6, 1.0000001e-5, -1.0000001e-5, 2.**-16, -2.**-16, 1e-40, -1e-40, 1.4e-45, 1.1754944e-38, -1.1754944e-38, 3.4028235e38, -3.4028235e38, np.inf, -np.inf, np.nan, 2.9766e29, 3e29, -3e29, 1, -1, 1e-20, -1e-20, 1e20, -1e20], np.float32)
def cases(kind):
    c = rng.uniform(-3000, 3000, (N, 3)); h = rng.uniform(.1, 60, (N, 3)); c2 = c + rng.normal(0, 60, (N, 3)); h2 = rng.uniform(.1, 60, (N, 3)); d = rng.normal(0, 25, (N, 3)) * (rng.random((N, 3)) < .8)
    X = np.zeros((N, 5, 4), np.float32); X[:, 0, :3] = c - h; X[:, 1, :3] = c + h; X[:, 2, :3] = d; X[:, 3, :3] = c2 - h2; X[:, 4, :3] = c2 + h2
    if kind == 1:                                                    # borders: gap = way, gap = 0, one step beside
        q = rng.integers(0, 8, (N, 3)); a0, a1, w, b0, b1 = [X[:, i, :3] for i in range(5)]
        for i, (f, g) in enumerate(((b0, a1), (b1, a0))):
            s = rng.integers(-2, 3, (N, 3)); t = np.where(q == i, g, f); t = np.where(q == 2 + i, g + w, t).astype(np.float32); k = q < 4; u = t.copy(); z = np.nextafter(t, np.float32(1e30)).astype(np.float32); y = np.nextafter(t, np.float32(-1e30)).astype(np.float32); f[:] = np.where(k & (s > 0), z, np.where(k & (s < 0), y, u))
        w[:] = np.where(q == 6, SP[rng.integers(2, 10, (N, 3))], w)
    if kind == 2: k = rng.random((N, 5, 3)) < .15; X[:, :, :3] = np.where(k, SP[rng.integers(0, len(SP), (N, 5, 3))], X[:, :, :3])       # special numbers here and there
    if kind == 3: X[:, :, :3] = np.ldexp(rng.uniform(-1, 1, (N, 5, 3)), rng.integers(-140, 128, (N, 5, 3)))                       # all sizes
    if kind == 4: X[:, :, :3] *= np.float32(2.) ** rng.integers(-24, 1, (N, 1, 1))                                               # small worlds around 2^-16
    X[:, :, 3] = SP[rng.integers(0, len(SP), (N, 5))]                                                                         # the fourth word is anything
    return X
def run(f, X, sh=0):
    b = X.astype('>f4').tobytes(); m.write(C + sh, b); m.write(R, bytes(8 * N)); r = m.call(sym['tst'], C, N, f, R, sh, limit=10 ** 9); return np.frombuffer(m.read(R, 8 * N), '>u4').reshape(N, 2).copy(), r.n
bad = 0; t = time.time(); tot = 0
for k in range(int(A[0]) if A else 10):
    kind = k % 5; X = cases(kind); sh = 4 * int(rng.integers(1, 4)) if k % 10 == 9 else 0; a, n0 = run(0x966828, X, sh); b, n1 = run(sym['bx_v'], X, sh); d = (a != b).any(1); tot += N; bad += d.sum()
    print('kind', kind, 'shift', sh, 'answers 1: %5d, time not 0: %5d' % ((a[:, 1] == 1).sum(), ((a[:, 1] == 1) & (a[:, 0] != 0)).sum()), 'instructions per call old %.0f new %.0f' % (n0 / N, n1 / N), 'different', d.sum())
    if d.any(): i = int(np.argmax(d)); print(X[i], [hex(x) for x in a[i]], [hex(x) for x in b[i]])
print('cases', tot, 'different', bad, '%.0f s' % (time.time() - t)); m.close()
