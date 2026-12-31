"""noise.py: difference of the last matrix row (c375) between the exact value and the figures' / the weapon's one, in pixels * w, as a function of the size of the eye's coordinates; many random cameras"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *
r = np.random.default_rng(1); sc = np.array([480., 360., 481.])
print('per size of the largest coordinate: figure alone (what the program as built leaves out), weapon alone, difference weapon - figure; 99 % and largest of x*480, y*360, w*481')
for E in (1000, 2000, 4000, 8000, 16000, 32000, 65536):
    A = []; B = []
    for i in range(1500):
        e = r.uniform(-E, E, 3); e[r.integers(3)] = E * (1 if r.random() < .5 else -1) * r.uniform(.9, 1); rec = camera(e, r.uniform(-180, 180), r.uniform(-85, 85), 0 if i & 1 else r.uniform(-180, 180)); a, b = chipmat(rec)[3], chipmat(rec, True)[3]; A.append(np.abs(a[[0, 1, 3]]) * sc); B.append(np.abs(b[[0, 1, 3]]) * sc)
        if i == 0: D = []
        D.append(np.abs((b - a)[[0, 1, 3]]) * sc)
    f = lambda X: ' '.join('%.2f/%.2f' % (np.quantile(np.array(X)[:, k], .99), np.array(X)[:, k].max()) for k in range(3)); print('%6d' % E, 'figure', f(A), '| weapon', f(B), '| difference', f(D))
