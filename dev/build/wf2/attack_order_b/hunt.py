"""hunt.py snap n seed margin(0.05 / 0.125) fix scaled(0 | 2 = rule of rules.py) sizes...: single real triangles (large ones first) seen almost from the edge by a near camera at a large distance from the middle of the world: does the culling program leave out a triangle
that the chip paints? Uses the exact numpy copy of the program with one triangle per camera; every hit is a complete case for the real program in the emulator (check.py)"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from spos import *
import collections, json
from same import limits
class One: pass
def sub(a, t, K):
    """the three corners of triangle t as an own small model"""
    v = a.T[t]; o = One(); o.P, o.W, o.B, o.sc, o.og = a.P[v], a.W[v], a.B[v], a.sc[v], a.og[v]; o.T = np.array([[0, 1, 2]]); u, inv = np.unique(o.B.reshape(-1), return_inverse=True); o.B = inv.reshape(o.B.shape); return o, u, K[v]
def case(lab, a, K, t, eye_rel, aim, roll, off, scaled, fix, e, weapon, zoom=1.0, near=4.0):
    """t = triangle, eye_rel = eye relative to the origin of the bones, off = place in the world of this origin"""
    o, u, k = sub(a, t, K); yaw = math.degrees(math.atan2(aim[1], aim[0])); pitch = -math.degrees(math.atan2(aim[2], math.hypot(aim[0], aim[1]))); eye = f32(eye_rel + off); org = eye.copy(); sh = org - off; M = lab.M0[u].copy(); M[:, :, 3] = f32(M[:, :, 3] - sh)
    rec = camera(eye, yaw, pitch, roll, 1.177786 * zoom, 2.093842 * zoom); X, Y, W, _ = own(o, M, rec, org, k, fix); s = 1.0
    if scaled == 1: s = max(1.0, float(np.abs(eye).sum()) / 8192)                      # first idea, no longer used
    if scaled == 2: s = float(limits(rec)[2]) / 4                                      # rule of the corrected program (rules.py, camera())
    if not (W > 4 * s).all(): return None
    bx, by, cx, cy = X[1] - X[0], Y[1] - Y[0], X[2] - X[0], Y[2] - Y[0]; m = 8 * e * e + 2 * e * (abs(bx) + abs(by) + abs(cx) + abs(cy)); c1 = bx * cy - by * cx; H = ref.chip(o, M, chipmat(rec, weapon), fs(org, F32(rec[64:67])), 'n'); F, P, cr = ref.judge(H, o.T, near); return c1, m, F[0], P[0], cr[0], W, rec, org
if __name__ == '__main__':
    name, n, seed, e, fix, scaled = ARG[0], int(ARG[1]), int(ARG[2]), float(ARG[3]), int(ARG[4]), int(ARG[5]); lab = Lab(name); a = lab.a; K = klass(a); r = np.random.default_rng(seed); p = lab.c0[a.T]; ed = np.linalg.norm(p - np.roll(p, 1, 1), axis=2); big = ed.max(1); nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ar = np.linalg.norm(nrm, axis=1) / 2
    if int(ARG[4]) == 0 and seed == 1: print('longest edge of the triangles: median %.2f, 99 %% %.1f, largest' % (np.median(big), np.quantile(big, .99)), np.sort(big)[-5:].round(1), '| area largest', np.sort(ar)[-5:].round(1))
    pool = np.nonzero((ar > .3) & (big > 2))[0]; wt = np.minimum(ar[pool], 200); wt = wt / wt.sum()
    for E in [float(x) for x in ARG[6:]]:
        C = collections.Counter(); best = -9; hits = []; use = 0
        for i in range(n):
            t = int(r.choice(pool, p=wt)); q = p[t]; N = nrm[t] / (2 * ar[t]); c = q.mean(0); d = r.normal(size=3); d -= (d @ N) * N; d /= np.linalg.norm(d); ext = np.max(np.abs((q - c) @ d)); off = r.uniform(-E, E, 3); off[r.integers(3)] = E * (1 if r.random() < .5 else -1) * r.uniform(.8, 1); roll = r.uniform(-180, 180) if i & 1 else 0.0; aim = d + r.normal(size=3) * .15; aim /= np.linalg.norm(aim); weapon = bool(i & 2); nl = 4.0
            if scaled == 2: yw = math.degrees(math.atan2(aim[1], aim[0])); pt = -math.degrees(math.atan2(aim[2], math.hypot(aim[0], aim[1]))); nl = 1.03 * float(limits(camera(f32(c + off), yw, pt, roll))[2])      # the near limit of the corrected rule at this place
            dist = nl + .2 + ext + r.uniform(0, 1.5) * r.integers(1, 4); eye = c - d * dist
            # find the height over the plane where the triangle turns over for the chip (bisection), then test next to it
            lo, hi = -.6, .6; f = lambda h: case(lab, a, K, t, eye + h * N, aim, roll, off, scaled, fix, e, weapon)
            A, B = f(lo), f(hi)
            if A is None or B is None or not (np.isfinite(A[4]) and np.isfinite(B[4])) or (A[4] > 0) == (B[4] > 0): C['no turn'] += 1; continue
            up = B[4] > 0
            for _ in range(18):
                mid = (lo + hi) / 2; x = f(mid)
                if x is None: break
                if (x[4] > 0) == up: hi = mid
                else: lo = mid
            C['tested'] += 1
            for h in np.concatenate([np.geomspace(1e-6, .02, 14)]):
                x = f((hi if up else lo) + (h if up else -h))
                if x is None: continue
                c1, m, F, P, cr, W = x[:6]
                if cr > 0 and F: use = max(use, -c1 / m)
                if F and c1 + m < 0: C['wrong ' + ('weapon' if weapon else 'figure')] += 1; C['wrong, with a sample'] += P; hits.append(dict(t=t, h=float((hi if up else lo) + (h if up else -h)), eye=(eye + ((hi if up else lo) + (h if up else -h)) * N).tolist(), aim=aim.tolist(), roll=roll, off=off.tolist(), weapon=weapon, cross=float(c1), margin=float(m), chip=float(cr), pixel=bool(P), W=W.tolist())); break
        print(name, 'world size', E, 'margin', e, 'c375 used' if fix else 'as built', 'scaled' if scaled else '', dict(C), 'largest part of the margin used %.3f' % use, flush=True); json.dump(hits, open(ME + '/sim/hits_%s_%g_%g_%d%d.json' % (name, E, e, fix, scaled), 'w'))
        for x in sorted(hits, key=lambda x: -x['chip'])[:3]: print('    triangle', x['t'], 'weapon' if x['weapon'] else 'figure', 'program %.2f + margin %.2f < 0, chip +%.2f px^2, paints a sample: %s, w' % (x['cross'], x['margin'], x['chip'], x['pixel']), np.round(x['W'], 2).tolist())
