"""the fast sorting in ref.judge against the slow way (clip every triangle), random triangles"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); import numpy as np, ref
r = np.random.default_rng(1); n = 60000; w = np.where(r.random(n) < .5, r.uniform(-8, 20, n), r.uniform(3, 5, n)); H = np.stack([r.uniform(-1.6, 1.6, n) * np.abs(w), r.uniform(-1.6, 1.6, n) * np.abs(w), np.zeros(n), w], 1).astype(np.float32).astype(np.float64); T = r.integers(0, n, (4000, 3)); F, P, c = ref.judge(H, T, 4.0); tw = w.astype(np.float32)[T]; bad = 0; k = 0
for j in range(len(T)):
    if (tw[j] >= 4).all() or (tw[j] < 4).all(): continue
    k += 1; Q = ref.clipnear([(H[v, 0], H[v, 1], H[v, 3]) for v in T[j]], 4.0); q = [(int(round(a / b_ * 480 * 4096 + 480 * 4096)), int(round(-b / b_ * 360 * 4096 + 360 * 4096))) for a, b, b_ in Q]; ar = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[i][1] * q[(i + 1) % len(q)][0] for i in range(len(q))); f = ref.touch(q, 960 * 4096, 720 * 4096, 4096)[0] if ar > 0 else False; bad += f != F[j]
print('triangles cut by the near plane', k, 'different answers', bad, 'paintable', int(F.sum()))
