"""boxtest.py number seed: 966828 against the new t_box: real calls, real calls with small and large changes, random boxes, touching borders, special numbers. Compared: answer and time, bit by bit"""
import sys, pickle, collections, time; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; import numpy as np
N, seed = int(A[0]), int(A[1]); R = np.random.default_rng(seed); O = pickle.load(open(mk.D + 't/boxcap.pkl', 'rb')); base = np.array([np.frombuffer(b''.join(q[4]), '>f4') for q in O]).astype('f4').reshape(-1, 5, 4)
b, y = mk.build('pbox', AT, (), regen=False); m = rig('fire', 'main'); m.write(AT, b); open(mk.D + 'drvbox/drvbox.S', 'w', newline='\n').write(open(mk.D + 'drvbox/drvbox.txt').read().replace('OLDFN', 'a%x' % y['old']).replace('NEWFN', 'a%x' % y['t_box'])); d, z = mk.build('drvbox', AT + 0x1000, ('-DTEST',)); m.write(AT + 0x1000, d); m.keep(); IN, OUT = 0x70000000, 0x71000000; K = 20000; m.map(IN, 80 * K + 4096); m.map(OUT, 16 * K + 4096); m.keep()
def cases(n):
    k = base[R.integers(0, len(base), n)].copy(); X = R.random(n); c = k[:, :, :3]
    a0, a1, D, b0, b1 = [c[:, i] for i in range(5)]
    q = X < 0.25; D[q] += (R.normal(0, 1, (n, 3)) * 10 ** R.uniform(-6, 3, (n, 1))).astype('f4')[q]                                # another way
    q = (X >= 0.25) & (X < 0.45); s = (R.normal(0, 1, (n, 3)) * 10 ** R.uniform(-3, 2, (n, 1))).astype('f4'); b0[q] += s[q]; b1[q] += s[q]; D[q] *= (10 ** R.uniform(0, 5, (n, 1))).astype('f4')[q]
    q = (X >= 0.45) & (X < 0.75)                                                                                                    # small whole numbers: many borders touch exactly
    p = R.integers(-6, 7, (n, 3)); w = R.integers(0, 5, (n, 3)); p2 = R.integers(-6, 7, (n, 3)); w2 = R.integers(0, 5, (n, 3)); v = R.integers(-6, 7, (n, 3)) * R.choice([1.0, 1.0, 0.0, 1e-5, 0.5, 1.0000001], (n, 3))
    a0[q] = p[q]; a1[q] = (p + w)[q]; b0[q] = p2[q]; b1[q] = (p2 + w2)[q]; D[q] = v[q]
    q = (X >= 0.75) & (X < 0.9); e = lambda: (1 + R.integers(-3, 4, (n, 3)) * 2.0 ** -23)                                             # differences of a few last bits around "touches"
    a0[q] = p[q]; a1[q] = (p + w)[q]; b0[q] = ((p + w + v) * e())[q]; b1[q] = ((p + w + v) * e() + w2)[q]; D[q] = (v * e())[q]
    q = X >= 0.95; S = np.array([0.0, -0.0, np.nan, np.inf, -np.inf, 1e-45, -1e-45, 1e-39, 1e-5, -1e-5, 1.0000001e-5, 3e38, -3e38, 1e-30, 1e30, 1, -1], 'f4'); t = R.random((n, 5, 3)) < 0.25; t[~q] = False; k[:, :, :3][t] = R.choice(S, t.sum())
    return k
T = collections.Counter(); bad = 0; t0 = time.time(); done = 0; slow = [0]
def cnt(mm): slow[0] += 1; return 'original'
while done < N and time.time() - t0 < 95:
    n = min(K, N - done); k = cases(n)
    if not done: k[:len(base)] = base[:n]
    m.write(IN, k.astype('>f4').tobytes()); m.write(OUT, b'\x7f\xc1\x23\x45' * 4 * n); x = m.call(AT + 0x1000, IN, OUT, n, limit=10 ** 10, check=False); assert x.stop == 'ret', m.where(x)
    o = np.frombuffer(m.read(OUT, 16 * n), '>u4').reshape(-1, 4); df = np.nonzero((o[:, 0] != o[:, 2]) | (o[:, 1] != o[:, 3]))[0]; bad += len(df); T.update(zip(o[:, 0].tolist(), (o[:, 1] == 0).tolist())); done += n
    for i in df[:3]: print('DIFFERENT', k[i, :, :3].tolist(), [hex(v) for v in o[i]])
    m.reset()
print('%d cases, %d DIFFERENT; answers (answer, time 0): %s; %.0f s' % (done, bad, dict(T), time.time() - t0))
# how many of the real calls take the quick way, and the cost of a call
m.write(IN, base.astype('>f4').tobytes()); m.hook(y['old'], py=cnt); m.call(y['t_box'], IN, IN + 16, IN + 32, IN + 48, IN + 64, OUT); slow[0] = 0
for i in range(len(base)): m.call(y['t_box'], *[IN + 80 * i + 16 * j for j in range(5)], OUT)
print('real calls: %d of %d go to the old function' % (slow[0], len(base))); m.unhook(y['old']); m.close()
