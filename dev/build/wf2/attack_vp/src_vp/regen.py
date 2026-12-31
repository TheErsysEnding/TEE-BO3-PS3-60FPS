"""Recognise what a program calculates (formula of every output) and build the shorter program for it.  regen.py [safe|dual|full] = all programs of the map: old against new with random corners and constants"""
import sys, pickle; sys.path.insert(0, '@BO3@/build/wf2/attack_vp/src_vp')
from vplib import *; from sym import *; from scanall import findall; import sched as SD, superops as SO
from vpgen import BONES, finish, block, inputs, SAFE, FULL, F
# (variant, example program, output) -> features; only the hash of the formula goes into the patch
LABEL = [('S', 0x304e89a0, 'HPOS H,COL0 C,COL1 F,TEX0 U,TEX1 N,TEX2 B,TEX3 T,TEX4 M,TEX5 P,TEX6 A,TEX7 X'), ('S', 0x33ea18f0, 'HPOS HZ'), ('S', 0x33e2dbd0, 'COL0 C1,TEX0 U+U1,TEX6 V'), ('S', 0x30512c10, 'COL0 C2'), ('S', 0x330d0060, 'COL0 CA'), ('S', 0x33f3a350, 'TEX0 U+D,TEX6 D,TEX7 XT'), ('S', 0x32ebc100, 'TEX8 G'), ('S', 0x314196b0, 'TEX8 GO,PSZ Z0'),
         ('K', 0x33139d30, 'HPOS H,COL0 C,COL1 F,TEX0 U,TEX1 N,TEX2 B,TEX3 T,TEX4 M,TEX5 P,TEX6 A,TEX7 X'), ('K', 0x339bf1c0, 'HPOS HZ'), ('K', 0x335627a0, 'TEX8 G'), ('K', 0x330258f0, 'TEX8 GL'), ('R', 0x3301cab0, 'HPOS H,TEX1 R1')]
TEXL = {'S': SO.LIT['S'], 'K': SO.LIT['K'], 'R': SO.LIT['R']}
def outputs(O): return {reg: tuple(O.get((reg, c)) for c in range(4)) for reg in range(len(OUT)) if any((reg, c) in O for c in range(4))}
class Known:
    def __init__(s, P):
        s.G = Graph(); s.F = {}; s.bad = {}
        for a, p in P.items():
            try: g, O, n = symbolic([decode(w) for w in p[0]], p[1], bits=2, G=s.G); s.F[a] = (outputs(O), n)
            except AssertionError as x: s.bad[a] = str(x)
        s.T = {}
        for v, a, l in LABEL:
            for x in l.split(','): o, f = x.split(); s.T.setdefault((OUT.index(o), s.F[a][0][OUT.index(o)]), (v, f.split('+')))
    def feats(s, a):
        """(variant, features) or (None, what is unknown)"""
        if a in s.bad: return None, s.bad[a]
        O, n = s.F[a]; h = s.T.get((0, O.get(0)))
        if h is None: return None, 'HPOS'
        v = h[0]; f = set()
        for reg, t in O.items():
            q = s.T.get((reg, t))
            if q is None:
                z = tuple(x if x is None or c < 3 else None for c, x in enumerate(t)); q = next((r for (g, k), r in s.T.items() if g == reg and k[:3] == z[:3] and reg in (8, 9, 10, 12) and (t[3] is None or s.G.val(t[3]) == 0)), None)     # TEX1, 2, 3, 5 without .w
            if q is None: return None, OUT[reg]
            if q[0] != v and any(x not in ('C', 'C1', 'C2', 'CA', 'U', 'U1', 'X', 'XT', 'GO', 'GL', 'Z0') for x in q[1]): return None, OUT[reg] + ' of another kind'
            f |= set(q[1])
        return v, f
PL = {}
def order(v, fn):
    if (v, fn) not in PL: g = fn.rstrip('0123456789'); p = SD.plan('E' if g == 'exact' and v == 'K' else v, {'safe': SAFE, 'dual': F(dual=1), 'full': FULL, 'exact': F(dual=1)}[g]); q = pickle.load(open('@BO3@/build/wf2/attack_vp/src_vp/sched_%s_%s.pkl' % (v, fn), 'rb'))[2]; PL[v, fn] = p.emit(q)
    return PL[v, fn]
def bones(): return [assemble(t.replace('c[467]', 'c[369]')) for t in BONES]
def texway(back):
    from vpgen import texway as T
    return [assemble(t.replace('c[467]', 'c[369]').replace('c[466]', 'c[370]')) for t in T(back)]
def build(v, f, fn='safe', both=1):
    """complete new program"""
    c = SD.take(order(v, fn), f)
    if v == 'K':
        c = finish(bones() + c)
        if both: n = len(c); c[0] = assemble('MUL R3, v.t7, c[369].x ; BRB -> %d bit1=0' % n); t = texway(14); [setattr(i, 'end', 0) for i in t]; c += t
        return c
    return finish(c)
if __name__ == '__main__':
    from check1 import verts, compare
    fn = sys.argv[1] if len(sys.argv) > 1 else 'safe'; P = findall(Mem().snap('fire')); K = Known(P); U = collections.Counter(); R = collections.Counter(); W = collections.defaultdict(float); rng = np.random.default_rng(4)
    for r in ('hf0', 'hf1'):
        for d in frame(Mem().cmd(r)): U[d.vp] += d.n
    V = verts(3000, 100); V[IN.index('t0')][:, 2:] = 0; worse = []; tot = [0, 0]
    for a, p in sorted(P.items(), key=lambda q: -U[q[0]]):
        v, f = K.feats(a)
        if v is None: R['unknown ' + f] += 1; W['unknown ' + f] += U[a]; continue
        old = [decode(w) for w in p[0]]; new = [decode(encode(i)) for i in build(v, f, fn)]
        C = rng.uniform(.1, 1, (512, 4)).astype(np.float32); C[376:379] = np.eye(4, dtype=np.float32)[:3] if v == 'K' else np.c_[np.linalg.qr(rng.normal(size=(3, 3)))[0], np.zeros(3)]; C[379] = (*rng.uniform(-300, 300, 3), 1); C[392] = (*rng.uniform(-20, 20, 3), 40)
        C[437] = (-4.39, -.0347, .075, -.0013863); C[438] = (.0124, 0, 0, 0); C[439] = (.6, .48, .64, 0); C[441] = (-6.46, 7.46, 0, 0); C[[381, 404]] = rng.uniform(.2, 1, (2, 4)); C[[382, 383, 405, 406]] = rng.uniform(-.5, .5, (4, 4)); C[402] = (.36, .48, .8, 0)
        for b in range(122): q = np.linalg.qr(rng.normal(size=(3, 3)))[0]; C[3 * b:3 * b + 3] = np.c_[q, rng.uniform(-30, 30, 3)]
        if v == 'R': Q = np.eye(4); Q[:3, :3] = np.linalg.qr(rng.normal(size=(3, 3)))[0]; C[400:404] = Q
        D1, D2 = C.copy(), C.copy()
        for q, x in p[1].items(): D1[q >> 2, q & 3] = f32(x)
        for q, x in TEXL[v].items(): D2[q] = x
        x, na = run(old, V, D1, 2); y, nb = run(new, V, D2, 2); w0 = p[3]; w1 = len(block(new, inputs(new), TEXL[v])); mask0 = [m for q, m in p[2] if q == 0x1ff0][0]; dif = []
        for reg in sorted(x):
            if reg not in y: dif.append(OUT[reg] + ' missing'); continue
            A, B = x[reg].astype(float), y[reg].astype(float)
            for c in range(4):
                if np.isnan(A[:, c]).all(): continue
                if reg in (8, 9, 10, 12) and c == 3: continue
                if np.isnan(B[:, c]).all(): dif.append('%s.%s missing' % (OUT[reg], X[c])); continue
                e = np.abs(A[:, c] - B[:, c]); s = max(np.nanmedian(np.abs(A[:, c])), 1e-3)
                if np.nanmax(e) > 0: dif.append('%s.%s %.1e' % (OUT[reg], X[c], np.nanmax(e) / s))
        if nb >= na or w1 > w0: worse.append('%x %s %d->%d words %d->%d' % (a, v, na, nb, w0, w1))
        R[v] += 1; W[v] += U[a]; tot[0] += U[a] * na; tot[1] += U[a] * nb
        print('%x %s idx %7d executed %3d -> %3d words %3d -> %3d in %x%s %s | %s' % (a, v, U[a], na, nb, w0, w1, mask0, '' if inputs(new) == mask0 else ' -> %x' % inputs(new), ' '.join(sorted(f)), ', '.join(dif)))
    print(R); print({k: int(x) for k, x in W.items()}); print('indices x instructions %.4g -> %.4g' % tuple(tot)); print('not shorter:', len(worse), worse[:60])
