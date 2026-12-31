"""bound.py n: is the limit n = max(4, sum / 2^19) of camera() (cull.c) large enough for the difference between the last matrix rows of the figures and of the weapon? Random cameras, all sizes of the world, zoom 0.5 to 12, all in one numpy step (exact SPU arithmetic)"""
import sys; N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *
r = np.random.default_rng(3); f32v = lambda v: np.asarray(v, np.float64).astype(np.float32).astype(np.float64)
def run(E, axis, n):
    e = r.uniform(-E, E, (n, 3))
    if axis: e *= r.choice([1, .01], (n, 3))
    k = r.integers(0, 3, n); e[np.arange(n), k] = E * r.choice([-1, 1], n) * r.uniform(.7, 1, n); e = f32v(e); yaw, pitch, roll = r.uniform(-np.pi, np.pi, n), r.uniform(-1.5, 1.5, n), r.choice([0, 1], n) * r.uniform(-np.pi, np.pi, n); z = np.exp(r.uniform(-.7, 2.5, n)) * r.choice([0, 1], n); z[z == 0] = 1
    cy, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll); O = np.zeros(n); fw = np.stack([cp * cy, cp * sy, -sp], 1); rt = np.stack([sy, -cy, O], 1); up = np.cross(rt, fw); r2 = cr[:, None] * rt + sr[:, None] * up; u2 = cr[:, None] * up - sr[:, None] * rt
    fx, fy = f32v(1.177786 * z), f32v(2.093842 * z); V = np.zeros((n, 4, 2)); V[:, :3, 0], V[:, :3, 1] = r2, u2; V[:, 3, 0], V[:, 3, 1] = -(e * r2).sum(1), -(e * u2).sum(1); V = f32v(V); F = np.stack([fx, fy], 1)[:, None]
    R = f32v(V * F); G = fm(V, F)                       # main program: rounded to nearest; drawing job for the weapon: cut off (the other terms of these columns are zero)
    last = lambda M: fa(fma(e[:, 2, None], M[:, 2], fm(e[:, 0, None], M[:, 0])), fa(fm(e[:, 1, None], M[:, 1]), M[:, 3])); d = np.abs(last(G) - last(R)) * [480., 360.]; nf = np.abs(last(R)) * [480., 360.]; A = (np.abs(fm(e[:, 0, None], R[:, 0])) + np.abs(fm(e[:, 1, None], R[:, 1])) + np.abs(fm(e[:, 2, None], R[:, 2]))) * [480. / 524288, 360. / 524288]; lim = np.maximum(4, A.max(1)); return d.max(1), nf.max(1), lim
print('size of the world | difference weapon - figure in pixel * w: largest | limit n: median, largest | largest error of a corner (difference / 2n) in pixels | the same for the old program (row left out, limit 4)')
for E in (1000, 4000, 8000, 16000, 32000, 65536, 131072):
    for axis in (0, 1): d, nf, lim = run(E, axis, N); print('%7d %s | %.2f | %.1f %.1f | %.4f | %.4f' % (E, 'one axis' if axis else 'all axes', d.max(), np.median(lim), lim.max(), (d / 2 / lim).max(), (nf / 8).max()))
