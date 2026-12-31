"""nearcost.py: how many triangles stay in the lists of the two snapshots when the back side rule starts at another distance (4 * s) - counted with the exact numpy copy"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from spos import *
for name in ('r20', 'fire'):
    lab = Lab(name); w, a = lab.w, lab.a; K = klass(a); X, Y, W, r = own(a, lab.M0, w.rec, np.array(w.org), K, True); print(name, 'eye', F32(w.rec[64:67]).tolist())
    lx, ly = W * 481 + 4.8, W * 361 + 3.6; f = np.where(K == 1, 1.0, 255.0); x, y = r[:, 0] / f, r[:, 1] / f; T = a.T; o = (x > lx)[T].all(1) | (x < -lx)[T].all(1) | (y > ly)[T].all(1) | (y < -ly)[T].all(1); bx, by, cx, cy = X[T[:, 1]] - X[T[:, 0]], Y[T[:, 1]] - Y[T[:, 0]], X[T[:, 2]] - X[T[:, 0]], Y[T[:, 2]] - Y[T[:, 0]]; S = abs(bx) + abs(by) + abs(cx) + abs(cy); c = bx * cy - by * cx
    for s in (1, 1.25, 1.5, 2, 3, 4, 8): b = (W[T] > 4 * s).all(1) & (c + .125 + .25 * S < 0); print('   near limit %.1f: kept %d' % (4 * s, int((~o & ~b).sum())), end='')
    print()
