"""same.py exe snap cameras seed offsets : the lists of the real program (emulator) against the rules written once more in numpy (exact SPU arithmetic, spos.py), triangle by triangle; the rules here = my corrected ones"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from spos import *
import collections
def limits(rec):
    F = F32(rec); C, e = F[32:48].reshape(4, 4), F[64:67]; f = lambda v: F32(U32(f32(np.array(v)))); a = fa(np.abs(fm(e[0], C[0])), fa(np.abs(fm(e[1], C[1])), np.abs(fm(e[2], C[2])))); p = fm(a[:2], f([480 / 524288, 360 / 524288])); n = max(4.0, float(p.max())); return fm(np.array([n, n, n]), f([1.2, .9, 1]))
def rules(a, M, rec, org, K):
    X, Y, W, r = own(a, M, rec, org, K, True); l = limits(rec); L = np.where((K == 1)[:, None], l, fm(l, 255.0)); lx, ly = fma(r[:, 2], 481.0, L[:, 0]), fma(r[:, 2], 361.0, L[:, 1]); T = a.T
    out = (r[:, 0] > lx)[T].all(1) | (-lx > r[:, 0])[T].all(1) | (r[:, 1] > ly)[T].all(1) | (-ly > r[:, 1])[T].all(1); nr = (r[:, 2] > L[:, 2])[T].all(1); q = lambda P, i, j: fs(P[T[:, i]], P[T[:, j]]); bx, by, cx, cy = q(X, 1, 0), q(Y, 1, 0), q(X, 2, 0), q(Y, 2, 0); d = fms(bx, cy, fm(by, cx)); p = fa(fa(abs(bx), abs(by)), fa(abs(cx), abs(cy))); d = fma(p, .25, fa(d, .125)); return out | (nr & (d < 0))
if __name__ == '__main__':
    exe, name, n, seed = ARG[0], ARG[1], int(ARG[2]), int(ARG[3]); lab = Lab(name); w, a = lab.w, lab.a; K = klass(a); r = np.random.default_rng(seed); T = collections.Counter(); offs = [float(v) for v in ARG[4].split(',')]
    for k in range(0, n, 12):
        C = cams(lab, min(12, n - k), r, offs, 0.0 if k % 24 else 3.0); s = msim.Script(); w.base(s, open(ME + '/sim/%s.bin' % exe, 'rb').read()); Ms = []
        for c in C: w.one(s, c['rec'], c['org'], 0x180000, extra=lambda q: Ms.append(lab.move(c['sh'], q)))
        O, txt, rc = msim.run('', w.regs, s, 'same', exe='/tmp/aob_' + exe, env=dict(SECS=600)); assert rc == 0, txt[-500:]
        for i, c in enumerate(C):
            X, R, mem = w.lists(O[5 * i:5 * i + 5]); g = np.concatenate([removed(x.I, R[q]) if R[q] is not None else np.zeros(x.nt, bool) for q, x in zip(a.id, a.S)]); full = np.concatenate([np.full(x.nt, R[q] is None) for q, x in zip(a.id, a.S)]); z = rules(a, Ms[i], c['rec'], c['org'], K); T['cameras'] += 1; T['triangles'] += len(g); T['left out'] += int(g.sum()); T['program leaves out more'] += int((g & ~z).sum()); T['program leaves out fewer'] += int((~g & z & ~full).sum()); T['in full lists'] += int(full.sum())
    print(exe, name, 'offsets', offs, dict(T))
