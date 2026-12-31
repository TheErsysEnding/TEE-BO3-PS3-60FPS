"""old program against new one with recorded constants and random vertices"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/attack_vp/src_vp')
from vplib import *; from vpx import *; from vpgen import *; import vprec as recipes
RN = np.random.default_rng(5)
def litconst(C, L=recipes.LIT):
    C = C.copy()
    for k, v in L.items(): C[k] = v
    return C
def consts(d, prog):
    C = np.zeros((512, 4), np.float32)
    for k, v in d.const.items(): C[k >> 2, k & 3] = f32(v)
    for k, v in prog.items(): C[k >> 2, k & 3] = f32(v)
    return C
def verts(n, nb):
    f = np.float32; q = lambda x, b: np.round(x * b) / b
    pos = np.c_[q(RN.uniform(-1, 1, (n, 3)), 32767), RN.choice([-1., 1.], n)]
    def unit(): v = RN.normal(size=(n, 3)); return v / np.linalg.norm(v, axis=1)[:, None]
    N = unit(); T = unit(); T -= (T * N).sum(1)[:, None] * N; T /= np.linalg.norm(T, axis=1)[:, None]
    w = RN.integers(0, 256, (n, 4)); k = RN.integers(1, 5, n); w[np.arange(4)[None] >= k[:, None]] = 0; s = w.sum(1); s[s == 0] = 1; w = np.round(w * 255 / s[:, None]); w[:, 0] += 255 - w.sum(1)
    col = RN.integers(0, 256, (n, 4)) / 255; uv = RN.uniform(-4, 4, (n, 4)); t1 = RN.uniform(0, 1, (n, 4)); w0 = np.zeros(n)
    A = {'pos': pos, 'nrm': np.c_[q(N, 511), w0], 't2': np.c_[q(T, 511), w0], 't6': w / 255, 't7': RN.integers(0, nb, (n, 4)).astype(float), 'col0': col, 't0': uv, 't1': t1}
    return {IN.index(k): v.astype(f) for k, v in A.items()}
def compare(A, B, name=''):
    r = {}
    for k in sorted(A):
        a, b = A[k], B.get(k)
        if b is None: r[OUT[k]] = 'missing'; continue
        t = []
        for c in range(4):
            x, y = a[:, c], b[:, c]
            if np.isnan(x).all(): continue
            if np.isnan(y).all(): t.append(X[c] + ':unset(old %s)' % ('%g' % x[0] if (x == x[0]).all() else '?')); continue
            e = np.abs(x.astype(float) - y); bad = np.isnan(x) != np.isnan(y); m = np.nanmax(e) if not np.isnan(e).all() else 0
            t.append('%s:%s' % (X[c], 'same' if (x == y).all() else '%.2g (of %.3g)%s' % (m, np.nanmax(np.abs(x)), ' NAN %d' % bad.sum() if bad.any() else '')))
        r[OUT[k]] = ' '.join(t)
    return r
if __name__ == '__main__':
    rec = Mem().cmd('hf0'); snap = Mem().snap('fire'); seen = collections.Counter()
    base = {'HPOS': 'H', 'COL0': 'v.col0', 'TEX0': 'v.t0.xy', 'TEX1': 'N.xyz', 'TEX2': 'B.xyz', 'TEX3': 'T.xyz', 'TEX5': 'P.xyz', 'COL1': 'F', 'TEX6': 'A.xyz', 'TEX7': 'c380'}
    want = {0x33138830: ('K', {}), 0x33139d30: ('K', {'TEX4': 'M'}), 0x304e7d40: ('S', {}), 0x304e89a0: ('S', {'TEX4': 'M'})}
    for d in frame(rec, consts=True):
        if d.vp not in want or d.step not in (14, 15, 16) or not d.n: continue
        seen[d.vp] += 1
        if seen[d.vp] not in (1, 40): continue
        W, K, O, n = parse_block(snap.u, d.vp); old = [decode(w) for w in W]; var, extra = want[d.vp]
        C = consts(d, K); nb = 0
        while 4 * (3 * nb) + 11 in d.const and nb < 122: nb += 1
        V = verts(4000, max(nb, 1)); a, na = run(old, V, C, d.bits or 0)
        for fn, fl in (('safe', SAFE), ('full', FULL)):
            c = generate(var, dict(base, **extra), fl, fixed=ROWS if var == 'K' else None)
            if var == 'K': c = [assemble(t) for t in BONES] + c
            c = finish([decode(encode(i)) for i in c]); b, nn = run(c, V, litconst(C)); print('%x step %d bones %d bits %s: old %d new %s %d' % (d.vp, d.step, nb, d.bits, na, fn, nn)); [print('     ', k, v) for k, v in compare(a, b).items()]
        print('fog', [' '.join('%.5g' % x for x in C[k]) for k in (436, 437, 438, 439, 440, 441)])
